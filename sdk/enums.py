"""String enums for the VXIL Bot API."""

from enum import Enum


class ButtonStyle(str, Enum):
    PRIMARY = "primary"
    SECONDARY = "secondary"
    SUCCESS = "success"
    DANGER = "danger"


class AckType(str, Enum):
    DEFERRED = "deferred"
    UPDATE_MESSAGE = "update_message"
    NEW_MESSAGE = "new_message"


class TransferStatus(str, Enum):
    SUBMITTED = "submitted"
    CONFIRMED = "confirmed"
    FAILED = "failed"
