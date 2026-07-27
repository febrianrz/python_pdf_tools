import requests
import xmltodict

from app.repositories.djp_client_interface import DjpValidationResult, UrlCheckResult


class DjpClient:
    """HTTP client for the DJP faktur-validation URL embedded in faktur QR codes."""

    def validate(self, qr_url: str) -> DjpValidationResult:
        response = requests.get(qr_url, timeout=10)
        if response.status_code != 200:
            return DjpValidationResult(ok=False, http_status=response.status_code, data={})

        parsed = xmltodict.parse(response.content)
        data = parsed.get("resValidateFakturPm", {}) or {}
        return DjpValidationResult(ok=True, http_status=response.status_code, data=data)

    def check_url(self, url: str) -> UrlCheckResult:
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return UrlCheckResult(status="valid", http_code=response.status_code)
            return UrlCheckResult(status="invalid", http_code=response.status_code)
        except Exception:
            return UrlCheckResult(status="invalid", http_code=None)
