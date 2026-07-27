import re

import numpy as np

from app.qr.qr_reader_interface import QrReaderInterface
from app.repositories.djp_client_interface import DjpClientInterface
from app.services.base_service import BaseService
from app.services.result import Result


def _search(pattern: str, text: str, group: int = 1) -> str | None:
    m = re.search(pattern, text, re.MULTILINE | re.IGNORECASE)
    return m.group(group).strip() if m else None


class FakturService(BaseService):
    """Decodes faktur pajak QR codes and cross-checks them against DJP.
    Composes its collaborators directly (no separate orchestration layer -
    matches DocumentVerificationService's confirmed convention)."""

    def __init__(self, qr_reader: QrReaderInterface, djp_client: DjpClientInterface):
        self._qr_reader = qr_reader
        self._djp_client = djp_client

    def verify(self, image: np.ndarray) -> Result:
        try:
            decoded_objects = self._qr_reader.decode_with_fallback(image)

            if len(decoded_objects) == 1:
                return self._verify_single_qr(decoded_objects[0])
            elif len(decoded_objects) >= 2:
                return self._verify_dual_qr(image, decoded_objects)
            else:
                return self.failed("QR code tidak ditemukan", code=404)
        except Exception as e:
            return self.failed(f"Terjadi kesalahan: {str(e)}")

    def extract_qr_url(self, image: np.ndarray) -> Result:
        try:
            decoded_objects = self._qr_reader.decode_basic(image)

            if len(decoded_objects) == 1:
                qr_data = decoded_objects[0].data.decode("utf-8")
                if qr_data.startswith("http"):
                    return self._fetch_djp_raw(qr_data)
                return self.ok(data={"data": qr_data})
            elif len(decoded_objects) >= 2:
                qr_right = sorted(decoded_objects, key=lambda obj: obj.rect.left)[-1]
                qr_data = qr_right.data.decode("utf-8")
                if qr_data.startswith("http"):
                    return self.ok(data={"url": qr_data})
                return self.ok(data={"data": qr_data})
            else:
                return self.failed("QR code tidak ditemukan", code=404)
        except Exception as e:
            return self.failed(f"Terjadi kesalahan: {str(e)}")

    # -- format 1: single QR -------------------------------------------------

    def _verify_single_qr(self, qr_obj) -> Result:
        qr_data = qr_obj.data.decode("utf-8")

        if qr_data.startswith("http"):
            return self._verify_format1_url(qr_data)
        elif "#" in qr_data:
            return self._verify_format1_delimited(qr_data)
        else:
            return self.ok(data={"raw_data": qr_data, "type": "format 1"})

    def _verify_format1_url(self, qr_data: str) -> Result:
        djp_result = self._djp_client.validate(qr_data)
        if not djp_result.ok:
            return self.failed(
                "Gagal menghubungi DJP",
                code=502,
                data={"error": "Gagal menghubungi DJP", "status_code": djp_result.http_status},
            )

        result = dict(djp_result.data)
        result["type"] = "format 1"

        url_check = self._djp_client.check_url(qr_data)
        result["url"] = qr_data
        result["urlStatus"] = url_check.status
        result["urlHttpCode"] = url_check.http_code

        return self.ok(data=result)

    def _verify_format1_delimited(self, qr_data: str) -> Result:
        parts = qr_data.split("#")
        try:
            data_json = {
                "penjual_nama": parts[0],
                "penjual_npwp": parts[1],
                "pembeli_nama": parts[2],
                "pembeli_npwp": parts[3],
                "nomor_faktur": parts[4],
                "tanggal_faktur": parts[5],
                "dpp": parts[6].replace(".", "").replace(",", "."),
                "ppn": parts[7].replace(".", "").replace(",", "."),
                "ppnbm": parts[8].replace(".", "").replace(",", "."),
                "status": parts[9],
                "type": "format 1",
            }
            return self.ok(data=data_json)
        except Exception as e:
            return self.failed(
                f"Gagal parsing data QR faktur: {str(e)}",
                code=422,
                data={"error": f"Gagal parsing data QR faktur: {str(e)}"},
            )

    # -- format 2: dual QR -----------------------------------------------------

    def _verify_dual_qr(self, image: np.ndarray, decoded_objects: list) -> Result:
        qr_objs = sorted(decoded_objects, key=lambda obj: obj.rect.left)
        qr_left = qr_objs[0]
        qr_right = qr_objs[-1]
        qr_data = qr_right.data.decode("utf-8")

        result = {"url": qr_data, "type": "format 2"}
        try:
            result.update(self._extract_invoice_fields(image))
        except Exception as e:
            result["ocr_error"] = str(e)

        left_parts = qr_left.data.decode("utf-8").split("#")
        if len(left_parts) >= 10:
            if not result.get("penjual_npwp"):
                result["penjual_npwp"] = left_parts[1]
            if not result.get("pembeli_nama"):
                result["pembeli_nama"] = left_parts[2]
            if not result.get("pembeli_npwp"):
                result["pembeli_npwp"] = left_parts[3]
            if not result.get("kode_nomor_faktur"):
                result["kode_nomor_faktur"] = left_parts[4]
            if not result.get("tanggal_faktur"):
                result["tanggal_faktur"] = left_parts[5]
            if not result.get("dasar_pengenaan_pajak"):
                result["dasar_pengenaan_pajak"] = left_parts[6]
            if not result.get("jumlah_ppn"):
                result["jumlah_ppn"] = left_parts[7]

        status_approval = result.get("status_approval")
        tanggal_faktur = result.get("tanggal_faktur")
        if len(left_parts) >= 10:
            status_approval = left_parts[9]
            raw_tgl = left_parts[5]
            m = re.match(r"(\d{2})-(\d{2})-(\d{4})", raw_tgl)
            tanggal_faktur = f"{m.group(1)}/{m.group(2)}/{m.group(3)}" if m else raw_tgl

        url_from_qr = result.get("url") or qr_data
        url_check = self._djp_client.check_url(url_from_qr) if url_from_qr.startswith("http") else None

        response = {
            "nomorFaktur": result.get("kode_nomor_faktur"),
            "tanggalFaktur": tanggal_faktur,
            "namaPenjual": result.get("penjual_nama"),
            "npwpPenjual": result.get("penjual_npwp"),
            "alamatPenjual": result.get("penjual_alamat"),
            "namaLawanTransaksi": result.get("pembeli_nama"),
            "npwpLawanTransaksi": result.get("pembeli_npwp"),
            "alamatLawanTransaksi": result.get("pembeli_alamat"),
            "detailTransaksi": {
                "nama": result.get("nama_barang"),
                "jumlahBarang": result.get("jumlah_barang"),
                "hargaSatuan": result.get("harga_jual"),
                "hargaTotal": result.get("harga_jual"),
                "diskon": result.get("diskon", "0"),
                "dpp": result.get("dasar_pengenaan_pajak"),
                "ppn": result.get("jumlah_ppn"),
                "ppnbm": result.get("jumlah_ppnbm", "0"),
                "tarifPpnbm": result.get("tarif_ppnbm", "0"),
            },
            "statusFaktur": result.get("status_faktur"),
            "statusApproval": status_approval,
            "type": "format 2",
            "url": url_from_qr,
            "urlStatus": url_check.status if url_check else "invalid",
            "urlHttpCode": url_check.http_code if url_check else None,
        }
        return self.ok(data=response)

    def _extract_invoice_fields(self, image: np.ndarray) -> dict:
        import pytesseract

        h_img, _w_img = image.shape[:2]
        img_bawah = image[h_img // 2:, :]
        try:
            ocr_text = pytesseract.image_to_string(img_bawah, lang="ind")
        except Exception:
            ocr_text = pytesseract.image_to_string(img_bawah, lang="eng")

        try:
            ocr_text_full = pytesseract.image_to_string(image, lang="eng")
        except Exception:
            ocr_text_full = pytesseract.image_to_string(image)

        return {
            "harga_jual": _search(r"Harga Jual.*?(\d{1,3}(?:\.\d{3})*,\d{2})", ocr_text),
            "dasar_pengenaan_pajak": _search(r"Dasar Pengenaan Pajak.*?(\d{1,3}(?:\.\d{3})*,\d{2})", ocr_text),
            "jumlah_ppn": _search(r"Jumlah PPN.*?(\d{1,3}(?:\.\d{3})*,\d{2})", ocr_text),
            "kode_nomor_faktur": _search(r"Kode dan Nomor Seri Faktur Pajak:?\s*([\d\-]+)", ocr_text_full),
            "penjual_nama": _search(r"Pengusaha Kena Pajak:?\s*Nama\s*:?\t*\s*(.+)", ocr_text_full),
            "penjual_alamat": _search(r"Pengusaha Kena Pajak:.*?Alamat\s*:?\t*\s*(.+)", ocr_text_full),
            "penjual_npwp": _search(r"Pengusaha Kena Pajak:.*?NPWP\s*:?\t*\s*([\d\.]+)", ocr_text_full),
            "pembeli_nama": _search(r"Pembeli.*?Nama\s*:?\t*\s*(.+)", ocr_text_full),
            "pembeli_alamat": _search(r"Pembeli.*?Alamat\s*:?\t*\s*(.+)", ocr_text_full),
            "pembeli_npwp": _search(r"Pembeli.*?NPWP\s*:?\t*\s*([\d\.]+)", ocr_text_full),
            "pembeli_email": _search(r"Email\s*[:\-]?\s*([\w\.-]+@[\w\.-]+)", ocr_text_full),
        }

    # -- extract-qr-url helpers -------------------------------------------------

    def _fetch_djp_raw(self, qr_data: str) -> Result:
        try:
            djp_result = self._djp_client.validate(qr_data)
        except Exception as e:
            return self.failed(
                f"Gagal fetch ke DJP: {str(e)}",
                code=500,
                data={"error": f"Gagal fetch ke DJP: {str(e)}"},
            )

        if not djp_result.ok:
            return self.failed(
                "Gagal menghubungi DJP",
                code=502,
                data={"error": "Gagal menghubungi DJP", "status_code": djp_result.http_status},
            )

        return self.ok(data=djp_result.data)
