"""VXIL Bot Python SDK."""

from .client import VXILBotClient
from .enums import AckType, ButtonStyle, TransferStatus
from .errors import ApiError, RateLimitError, ServerError, VXILError
from .models import (
    ActionRow,
    BotMessage,
    Button,
    ButtonClickedEvent,
    DeliveryFailedEvent,
    MessageAuthor,
    MessageReceivedEvent,
    MessageSentEvent,
    TokenBalance,
    TransferResult,
    Wallet,
)

__all__ = [
    # Client
    "VXILBotClient",
    # Enums
    "AckType",
    "ButtonStyle",
    "TransferStatus",
    # Errors
    "VXILError",
    "ApiError",
    "RateLimitError",
    "ServerError",
    # Models — Components
    "Button",
    "ActionRow",
    # Models — Core
    "MessageAuthor",
    "BotMessage",
    # Models — Wallet
    "TokenBalance",
    "Wallet",
    "TransferResult",
    # Models — Events
    "MessageReceivedEvent",
    "MessageSentEvent",
    "ButtonClickedEvent",
    "DeliveryFailedEvent",
]
