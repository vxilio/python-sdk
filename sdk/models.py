"""Frozen dataclasses for all VXIL Bot API shapes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Self

from .enums import ButtonStyle, TransferStatus


# ── Components ──────────────────────────────────────────────────────


@dataclass(frozen=True)
class Button:
    label: str
    style: ButtonStyle
    custom_id: str
    disabled: bool = False

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(
            label=data["label"],
            style=ButtonStyle(data["style"]),
            custom_id=data["custom_id"],
            disabled=data.get("disabled", False),
        )


@dataclass(frozen=True)
class ActionRow:
    components: list[Button] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(
            components=[Button.from_dict(b) for b in data.get("components", [])],
        )


# ── Core ────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class MessageAuthor:
    id: str
    username: str

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(id=data["id"], username=data["username"])


@dataclass(frozen=True)
class BotMessage:
    id: str
    conversation_id: str
    author: MessageAuthor
    content: str
    created_at: str
    edited_at: str | None = None
    components: list[ActionRow] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(
            id=data["id"],
            conversation_id=data["conversation_id"],
            author=MessageAuthor.from_dict(data["author"]),
            content=data["content"],
            created_at=data["created_at"],
            edited_at=data.get("edited_at"),
            components=[
                ActionRow.from_dict(r) for r in data.get("components", [])
            ],
        )


# ── Wallet ──────────────────────────────────────────────────────────


@dataclass(frozen=True)
class TokenBalance:
    mint: str
    symbol: str
    balance: str

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(
            mint=data["mint"],
            symbol=data["symbol"],
            balance=data["balance"],
        )


@dataclass(frozen=True)
class Wallet:
    wallet_id: str
    address: str
    sol_balance: str
    tokens: list[TokenBalance] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(
            wallet_id=data["wallet_id"],
            address=data["address"],
            sol_balance=data["sol_balance"],
            tokens=[TokenBalance.from_dict(t) for t in data.get("tokens", [])],
        )


@dataclass(frozen=True)
class TransferResult:
    transfer_id: str
    status: TransferStatus
    signature: str

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(
            transfer_id=data["transfer_id"],
            status=TransferStatus(data["status"]),
            signature=data["signature"],
        )


# ── Events ──────────────────────────────────────────────────────────


@dataclass(frozen=True)
class MessageReceivedEvent:
    event_id: str
    bot_id: str
    message: BotMessage
    received_at: str

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(
            event_id=data["event_id"],
            bot_id=data["bot_id"],
            message=BotMessage.from_dict(data["message"]),
            received_at=data["received_at"],
        )


@dataclass(frozen=True)
class MessageSentEvent:
    event_id: str
    bot_id: str
    message: BotMessage

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(
            event_id=data["event_id"],
            bot_id=data["bot_id"],
            message=BotMessage.from_dict(data["message"]),
        )


@dataclass(frozen=True)
class ButtonClickedEvent:
    interaction_id: str
    custom_id: str
    message_id: str
    conversation_id: str
    user: MessageAuthor
    clicked_at: str

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(
            interaction_id=data["interaction_id"],
            custom_id=data["custom_id"],
            message_id=data["message_id"],
            conversation_id=data["conversation_id"],
            user=MessageAuthor.from_dict(data["user"]),
            clicked_at=data["clicked_at"],
        )


@dataclass(frozen=True)
class DeliveryFailedEvent:
    event_id: str
    bot_id: str
    message_id: str
    conversation_id: str
    reason: str

    @classmethod
    def from_dict(cls, data: dict) -> Self:
        return cls(
            event_id=data["event_id"],
            bot_id=data["bot_id"],
            message_id=data["message_id"],
            conversation_id=data["conversation_id"],
            reason=data.get("reason", "unknown"),
        )
