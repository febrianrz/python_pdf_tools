from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class DjpValidationResult:
    ok: bool
    http_status: int
    data: dict


@dataclass(frozen=True)
class UrlCheckResult:
    status: str  # "valid" | "invalid"
    http_code: int | None


class DjpClientInterface(Protocol):
    """Contract for talking to the DJP (Direktorat Jenderal Pajak) faktur
    validation endpoint encoded in a faktur QR code, colocated with its
    implementation per this project's convention (no central Contracts/ folder)."""

    def validate(self, qr_url: str) -> DjpValidationResult: ...

    def check_url(self, url: str) -> UrlCheckResult: ...
