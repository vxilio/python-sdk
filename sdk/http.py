"""Internal HTTP client with retry logic."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import aiohttp

from .errors import ApiError, RateLimitError, ServerError

log = logging.getLogger("vxil_bot.http")

_BASE_URL = "https://api.vxil.io/api/bot/v1"
_MAX_RETRIES = 3
_BACKOFF_BASE = 1.0
_BACKOFF_CAP = 30.0

_NON_RETRIABLE = {400, 401, 402, 403, 404, 409}


class _HTTPClient:
    """Low-level aiohttp wrapper with auth and retry logic."""

    def __init__(self, token: str, base_url: str = _BASE_URL) -> None:
        self._token = token
        self._base_url = base_url.rstrip("/")
        self._session: aiohttp.ClientSession | None = None

    async def _ensure_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                headers={
                    "Authorization": f"Bot {self._token}",
                    "Content-Type": "application/json",
                },
            )
        return self._session

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()

    # ── Core request ────────────────────────────────────────────────

    async def request(
        self,
        method: str,
        path: str,
        *,
        json: dict[str, Any] | None = None,
    ) -> Any:
        session = await self._ensure_session()
        url = f"{self._base_url}{path}"

        for attempt in range(_MAX_RETRIES):
            async with session.request(method, url, json=json) as resp:
                request_id = resp.headers.get("x-request-id")

                # ── Success ─────────────────────────────────────
                if resp.status < 300:
                    if resp.content_length == 0:
                        return None
                    return await resp.json()

                # ── Non-retriable client errors ─────────────────
                if resp.status in _NON_RETRIABLE:
                    body = await resp.json() if resp.content_length else {}
                    raise ApiError(
                        status_code=resp.status,
                        code=body.get("code"),
                        message=body.get("message", resp.reason or ""),
                        request_id=request_id,
                    )

                # ── 429 Rate limit ──────────────────────────────
                if resp.status == 429:
                    retry_after = float(
                        resp.headers.get("Retry-After", "1")
                    )
                    if attempt < _MAX_RETRIES - 1:
                        log.warning(
                            "Rate limited, sleeping %.1fs (attempt %d/%d)",
                            retry_after,
                            attempt + 1,
                            _MAX_RETRIES,
                        )
                        await asyncio.sleep(retry_after)
                        continue
                    raise RateLimitError(
                        retry_after=retry_after, request_id=request_id
                    )

                # ── 5xx Server error ────────────────────────────
                if resp.status >= 500:
                    if attempt < _MAX_RETRIES - 1:
                        delay = min(
                            _BACKOFF_BASE * (2**attempt), _BACKOFF_CAP
                        )
                        log.warning(
                            "Server error %d, retrying in %.1fs (attempt %d/%d)",
                            resp.status,
                            delay,
                            attempt + 1,
                            _MAX_RETRIES,
                        )
                        await asyncio.sleep(delay)
                        continue
                    raise ServerError(
                        status_code=resp.status, request_id=request_id
                    )

        # Should not reach here, but satisfy type checkers
        raise ServerError(status_code=500, request_id=None)  # pragma: no cover

    # ── Convenience verbs ───────────────────────────────────────────

    async def get(self, path: str) -> Any:
        return await self.request("GET", path)

    async def post(self, path: str, *, json: dict[str, Any] | None = None) -> Any:
        return await self.request("POST", path, json=json)

    async def patch(self, path: str, *, json: dict[str, Any] | None = None) -> Any:
        return await self.request("PATCH", path, json=json)

    async def delete(self, path: str) -> Any:
        return await self.request("DELETE", path)
