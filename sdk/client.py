"""VXILBotClient — unified REST + Socket.IO client."""

from __future__ import annotations

import asyncio
import dataclasses
import logging
from collections import defaultdict
from typing import Any, Callable, Coroutine

import socketio

from .enums import AckType
from .http import _HTTPClient
from .models import (
    ActionRow,
    BotMessage,
    ButtonClickedEvent,
    DeliveryFailedEvent,
    MessageReceivedEvent,
    MessageSentEvent,
    TransferResult,
    Wallet,
)

log = logging.getLogger("vxil_bot")

# Maps Socket.IO event names → model constructors
_EVENT_PARSERS: dict[str, type] = {
    "message.received": MessageReceivedEvent,
    "message.sent": MessageSentEvent,
    "interaction.button_clicked": ButtonClickedEvent,
    "message.delivery_failed": DeliveryFailedEvent,
}

_WS_URL = "wss://api.vxil.io"

EventHandler = Callable[..., Coroutine[Any, Any, None]]


class VXILBotClient:
    """High-level bot client wrapping the VXIL REST API and Socket.IO events.

    Parameters
    ----------
    token:
        Bot token (the value after ``Bot`` in the auth header).
    base_url:
        Override the REST base URL (for testing).
    ws_url:
        Override the Socket.IO URL (for testing).
    """

    def __init__(
        self,
        token: str,
        *,
        base_url: str = "https://api.vxil.io/api/bot/v1",
        ws_url: str = _WS_URL,
    ) -> None:
        self._token = token
        self._ws_url = ws_url
        self._http = _HTTPClient(token, base_url)
        self._sio = socketio.AsyncClient(reconnection=True)
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)
        self._register_sio_events()

    # ── Lifecycle ───────────────────────────────────────────────────

    async def start(self) -> None:
        """Connect the Socket.IO transport."""
        await self._sio.connect(
            self._ws_url,
            auth={"token": self._token},
            transports=["websocket"],
        )
        log.info("Connected to %s", self._ws_url)

    async def close(self) -> None:
        """Disconnect Socket.IO and close the HTTP session."""
        if self._sio.connected:
            await self._sio.disconnect()
        await self._http.close()
        log.info("Disconnected")

    async def run(self) -> None:
        """Start the client and block until disconnected."""
        await self.start()
        await self._sio.wait()

    async def __aenter__(self) -> VXILBotClient:
        await self.start()
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    # ── Event registration ──────────────────────────────────────────

    def on(self, event: str) -> Callable[[EventHandler], EventHandler]:
        """Decorator to register an event handler.

        Usage::

            @bot.on("message.received")
            async def handler(event: MessageReceivedEvent):
                ...
        """
        def decorator(func: EventHandler) -> EventHandler:
            self._handlers[event].append(func)
            return func
        return decorator

    def _register_sio_events(self) -> None:
        """Wire raw Socket.IO events to typed dispatch."""
        for event_name, model_cls in _EVENT_PARSERS.items():
            self._sio.on(event_name, self._make_dispatcher(event_name, model_cls))

    def _make_dispatcher(
        self, event_name: str, model_cls: type
    ) -> Callable[..., Coroutine[Any, Any, None]]:
        async def _dispatch(data: dict) -> None:
            parsed = model_cls.from_dict(data)
            for handler in self._handlers.get(event_name, []):
                try:
                    await handler(parsed)
                except Exception:
                    log.exception("Error in handler for %s", event_name)

        return _dispatch

    # ── Messages ────────────────────────────────────────────────────

    async def send_message(
        self,
        conversation_id: str,
        content: str,
        *,
        components: list[ActionRow] | None = None,
        reply_to_message_id: str | None = None,
        idempotency_key: str | None = None,
    ) -> BotMessage:
        """Send a message to a conversation."""
        payload: dict[str, Any] = {
            "conversation_id": conversation_id,
            "content": content,
        }
        if components is not None:
            payload["components"] = [dataclasses.asdict(r) for r in components]
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        if idempotency_key is not None:
            payload["idempotency_key"] = idempotency_key

        data = await self._http.post("/messages/send", json=payload)
        return BotMessage.from_dict(data["message"])

    async def edit_message(
        self,
        message_id: str,
        *,
        content: str | None = None,
        components: list[ActionRow] | None = None,
        idempotency_key: str | None = None,
    ) -> BotMessage:
        """Edit a previously sent message."""
        payload: dict[str, Any] = {}
        if content is not None:
            payload["content"] = content
        if components is not None:
            payload["components"] = [dataclasses.asdict(r) for r in components]
        if idempotency_key is not None:
            payload["idempotency_key"] = idempotency_key

        data = await self._http.patch(f"/messages/{message_id}", json=payload)
        return BotMessage.from_dict(data["message"])

    async def delete_message(self, message_id: str) -> bool:
        """Delete a message sent by this bot."""
        data = await self._http.delete(f"/messages/{message_id}")
        return bool(data and data.get("ok"))

    # ── Interactions ────────────────────────────────────────────────

    async def ack_interaction(
        self,
        interaction_id: str,
        type: AckType,
        *,
        content: str | None = None,
        components: list[ActionRow] | None = None,
    ) -> bool:
        """Acknowledge a button interaction."""
        payload: dict[str, Any] = {"type": type.value}
        if content is not None:
            payload["content"] = content
        if components is not None:
            payload["components"] = [dataclasses.asdict(r) for r in components]

        data = await self._http.post(
            f"/interactions/{interaction_id}/ack", json=payload
        )
        return bool(data and data.get("ok"))

    # ── Wallet ──────────────────────────────────────────────────────

    async def get_wallet(self) -> Wallet:
        """Read the bot wallet address and balances."""
        data = await self._http.get("/wallet")
        return Wallet.from_dict(data)

    async def transfer(
        self,
        to_address: str,
        asset: str,
        amount: str,
        *,
        memo: str | None = None,
        idempotency_key: str | None = None,
    ) -> TransferResult:
        """Execute a SOL or token transfer from the bot wallet."""
        payload: dict[str, Any] = {
            "to_address": to_address,
            "asset": asset,
            "amount": amount,
        }
        if memo is not None:
            payload["memo"] = memo
        if idempotency_key is not None:
            payload["idempotency_key"] = idempotency_key

        data = await self._http.post("/wallet/transfers", json=payload)
        return TransferResult.from_dict(data)
