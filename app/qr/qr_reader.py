import cv2
import numpy as np
from pyzbar.pyzbar import decode


class _DetectedQr:
    """Wraps cv2.QRCodeDetector's plain string result so it looks like a
    pyzbar Decoded object to callers (matches the pre-refactor DummyObj)."""

    def __init__(self, data: str):
        self.data = data.encode()


class QrReader:
    """QR decoding with the crop/split/resize fallback chain the original
    faktur scanner used when a straight Otsu-threshold decode finds nothing."""

    def decode_basic(self, image: np.ndarray) -> list:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        _, bw_im = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return decode(bw_im)

    def decode_with_fallback(self, image: np.ndarray) -> list:
        decoded_objects = self.decode_basic(image)

        if len(decoded_objects) == 0:
            decoded_objects = self._decode_bottom_split(image)

        if len(decoded_objects) == 0:
            decoded_objects = self._decode_bottom_half_resized(image)

        return decoded_objects

    def _decode_bottom_split(self, image: np.ndarray) -> list:
        # Tidak ditemukan QR code di gambar utuh: crop area bawah 40%, split
        # jadi kiri & kanan, decode satu per satu.
        h_img, w_img = image.shape[:2]
        crop_y = int(h_img * 0.6)
        img_bottom = image[crop_y:, :]
        mid_x = w_img // 2
        left_half = img_bottom[:, :mid_x]
        right_half = img_bottom[:, mid_x:]

        decoded_left = self.decode_basic(left_half)
        decoded_right = self.decode_basic(right_half)
        return list(decoded_right) + list(decoded_left)

    def _decode_bottom_half_resized(self, image: np.ndarray) -> list:
        # Fallback terakhir: crop bagian bawah 50%, resize besar, lalu scan QR.
        h_img, w_img = image.shape[:2]
        img_bawah = image[h_img // 2:, :]
        img_bawah = cv2.resize(img_bawah, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        decoded_objects = self.decode_basic(img_bawah)

        if len(decoded_objects) == 0:
            detector = cv2.QRCodeDetector()
            data, _points, _ = detector.detectAndDecode(img_bawah)
            if data:
                decoded_objects = [_DetectedQr(data)]

        return decoded_objects
