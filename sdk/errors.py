"""Exception hierarchy for the VXIL Bot SDK."""

from __future__ import annotations


class VXILError(Exception):
    """Base exception for all VXIL SDK errors."""


class ApiError(VXILError):
    """Non-retriable HTTP error (400/401/403/404/409)."""

    def __init__(
        self,
        *,
        status_code: int,
        code: str | None = None,
        message: str = "",
        request_id: str | None = None,
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        self.request_id = request_id
        super().__init__(f"[{status_code}] {code or 'error'}: {message}")


class RateLimitError(VXILError):
    """429 — rate-limit retries exhausted."""

    def __init__(
        self,
        *,
        retry_after: float | None = None,
        request_id: str | None = None,
    ) -> None:
        self.retry_after = retry_after
        self.request_id = request_id
        super().__init__(
            f"Rate limited (retry_after={retry_after}s, request_id={request_id})"
        )


class ServerError(VXILError):
    """5xx — server-error retries exhausted."""

    def __init__(
        self,
        *,
        status_code: int,
        request_id: str | None = None,
    ) -> None:
        self.status_code = status_code
        self.request_id = request_id
        super().__init__(f"Server error {status_code} (request_id={request_id})")
