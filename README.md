# VXIL Bot Python SDK

Typed Python SDK for the VXIL Bot API, wraps REST endpoints and Socket.IO events behind a single `VXILBotClient` class.

## Install

```bash
cd python-sdk
pip install -e .
```

## Quick Start

```bash
export VXIL_BOT_TOKEN="your_token"
python examples/interaction_bot.py
```

## Usage

```python
import asyncio
from vxil_bot import VXILBotClient, MessageReceivedEvent

bot = VXILBotClient("your_token")

@bot.on("message.received")
async def on_message(event: MessageReceivedEvent):
    await bot.send_message(event.message.conversation_id, "Hello!")

asyncio.run(bot.run())
```

## API Reference

### `VXILBotClient(token, *, base_url=, ws_url=)`

**Lifecycle**

| Method | Description |
|--------|-------------|
| `await bot.run()` | Connect and block until disconnected |
| `await bot.start()` | Connect (non-blocking) |
| `await bot.close()` | Disconnect and clean up |
| `async with bot:` | Context manager (start + close) |

**Messages**

| Method | Returns |
|--------|---------|
| `send_message(conversation_id, content, *, components, reply_to_message_id, idempotency_key)` | `BotMessage` |
| `edit_message(message_id, *, content, components, idempotency_key)` | `BotMessage` |
| `delete_message(message_id)` | `bool` |

**Interactions**

| Method | Returns |
|--------|---------|
| `ack_interaction(interaction_id, type, *, content, components)` | `bool` |

**Wallet**

| Method | Returns |
|--------|---------|
| `get_wallet()` | `Wallet` |
| `transfer(to_address, asset, amount, *, memo, idempotency_key)` | `TransferResult` |

**Events** — register handlers with `@bot.on(event_name)`:

| Event | Payload Type |
|-------|-------------|
| `message.received` | `MessageReceivedEvent` |
| `message.sent` | `MessageSentEvent` |
| `interaction.button_clicked` | `ButtonClickedEvent` |
| `message.delivery_failed` | `DeliveryFailedEvent` |
