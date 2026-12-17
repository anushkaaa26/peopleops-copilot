"""Webhook-ready Telegram Bot Adapter wired directly to Ask HR backend."""
from __future__ import annotations

import os
from typing import Any
import httpx
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.agents.ask_hr_graph import run_ask_hr
from app.config import get_settings
from app.models.schemas import UserRole

router = APIRouter(prefix="/api/telegram", tags=["Telegram Bot"])


class TelegramChat(BaseModel):
    id: int | str
    type: str = "private"


class TelegramUser(BaseModel):
    id: int | str = 1001
    username: str | None = None
    first_name: str | None = "Kaveri Employee"


class TelegramMessage(BaseModel):
    message_id: int = 1
    chat: TelegramChat
    from_user: TelegramUser | None = Field(default=None, alias="from")
    text: str = ""


class TelegramUpdate(BaseModel):
    update_id: int = 1
    message: TelegramMessage | None = None


def _format_telegram_reply(ask_resp: Any) -> str:
    citations = " ".join(c.citation_tag for c in ask_resp.citations)
    reply = ask_resp.answer
    if citations and citations not in reply:
        reply += f"\n\nSources: {citations}"
    if not ask_resp.grounded:
        reply += "\n\nReply /escalate to create an HR Support Ticket in PeopleOps Copilot."
    if ask_resp.trust.pii_redacted_count > 0:
        reply += f"\n\n[Privacy Guard: {ask_resp.trust.pii_redacted_count} PII field(s) redacted before LLM]"
    return reply


@router.post("/webhook")
def telegram_webhook(update: TelegramUpdate) -> dict:
    """Handle Telegram Bot API Webhook update via the exact same Ask HR LangGraph backend."""
    if not update.message or not update.message.text.strip():
        return {"ok": True, "ignored": True, "reason": "No text message in update"}

    raw_text = update.message.text.strip()
    if raw_text.startswith("/start"):
        reply_text = (
            "Namaste! Welcome to Kaveri Digital Group's PeopleOps Copilot on Telegram.\n"
            "Ask me anything about Leave, Gurugram WFO, POSH, Mediclaim, ESOPs, or IT Security."
        )
        return {
            "ok": True,
            "channel": "telegram",
            "chat_id": update.message.chat.id,
            "reply_text": reply_text,
        }

    # Telegram employees default strictly to least-privilege Employee role
    ask_resp = run_ask_hr(raw_text, role=UserRole.EMPLOYEE, channel="telegram")
    reply_text = _format_telegram_reply(ask_resp)

    settings = get_settings()
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", settings.telegram_bot_token).strip()
    dispatched_to_telegram = False
    if bot_token:
        try:
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            with httpx.Client(timeout=5.0) as client:
                r = client.post(url, json={"chat_id": update.message.chat.id, "text": reply_text})
                dispatched_to_telegram = r.status_code == 200
        except Exception:
            dispatched_to_telegram = False

    return {
        "ok": True,
        "channel": "telegram",
        "chat_id": update.message.chat.id,
        "dispatched_to_telegram_api": dispatched_to_telegram,
        "reply_text": reply_text,
        "ask_hr_response": ask_resp.model_dump(),
    }
