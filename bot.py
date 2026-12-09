"""ربط أوامر تيليجرام بـ SocialMediaManagerAgent."""
import logging

import httpx

import config
from agents import get_agent

log = logging.getLogger("bot")


def _api(method: str) -> str:
    return f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/{method}"


async def send_message(chat_id, text: str) -> None:
    chunks = [text[i:i + 3900] for i in range(0, len(text), 3900)] or ["..."]
    async with httpx.AsyncClient(timeout=20) as client:
        for chunk in chunks:
            r = await client.post(_api("sendMessage"), json={
                "chat_id": chat_id, "text": chunk, "disable_web_page_preview": True})
            if r.status_code >= 400:
                log.warning("فشل إرسال الرسالة: %s", r.text[:200])


async def _typing(chat_id) -> None:
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            await client.post(_api("sendChatAction"),
                              json={"chat_id": chat_id, "action": "typing"})
    except Exception:
        pass


async def handle_update(update: dict) -> None:
    msg = update.get("message") or update.get("edited_message")
    if not msg or not msg.get("text"):
        return
    chat_id = msg["chat"]["id"]
    if str(chat_id) != str(config.ADMIN_CHAT_ID):
        log.info("تجاهل رسالة من محادثة غير مصرح بها: %s", chat_id)
        return

    parts = msg["text"].strip().split(maxsplit=1)
    cmd = parts[0].split("@")[0].lower()
    arg = parts[1] if len(parts) > 1 else ""
    agent = get_agent()

    try:
        if cmd in ("/start", "/help"):
            reply = await agent.handle_start()
        elif cmd == "/post":
            await _typing(chat_id)
            reply = await agent.handle_post(arg)
        elif cmd == "/report":
            await _typing(chat_id)
            reply = await agent.handle_report()
        elif cmd == "/stage":
            reply = await agent.handle_stage(arg)
        elif cmd == "/points":
            reply = await agent.handle_points()
        elif cmd == "/improve":
            await _typing(chat_id)
            reply = await agent.handle_improve(arg)
        else:
            reply = "أمر غير معروف. أرسل /start لعرض الأوامر."
    except Exception:
        log.exception("خطأ أثناء معالجة الأمر %s", cmd)
        reply = "⚠️ حدث خطأ غير متوقع، حاول مجدداً بعد قليل."
    await send_message(chat_id, reply)


async def setup_webhook() -> None:
    base = config.WEBHOOK_BASE_URL or config.RENDER_EXTERNAL_URL
    if not config.TELEGRAM_BOT_TOKEN or not base:
        log.warning("لم يُضبط الويب هوك: TELEGRAM_BOT_TOKEN أو رابط الخدمة ناقص")
        return
    payload = {"url": base.rstrip("/") + "/webhook", "allowed_updates": ["message"]}
    if config.WEBHOOK_SECRET:
        payload["secret_token"] = config.WEBHOOK_SECRET
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post(_api("setWebhook"), json=payload)
        log.info("setWebhook: %s", r.text[:200])
        await client.post(_api("setMyCommands"), json={"commands": [
            {"command": "start", "description": "ترحيب وعرض الأوامر"},
            {"command": "post", "description": "توليد منشور جديد"},
            {"command": "report", "description": "تقرير حركة الحسابات"},
            {"command": "stage", "description": "تبديل المرحلة"},
            {"command": "points", "description": "رصيد النقاط اليومية"},
            {"command": "improve", "description": "تحسين نص منشور"},
        ]})
