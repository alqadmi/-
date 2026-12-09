import hmac
import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException, Request

import bot
import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
# مهم: httpx يطبع الروابط الكاملة وفيها توكن تيليجرام وMeta، فنخفض مستواه
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    missing = config.missing_required()
    if missing:
        log.warning("متغيرات بيئة ناقصة: %s", ", ".join(missing))
    try:
        await bot.setup_webhook()
    except Exception:
        log.exception("فشل ضبط الويب هوك")
    yield


app = FastAPI(title="Social Media Manager Bot", lifespan=lifespan)


@app.get("/")
@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/webhook")
async def webhook(
    request: Request,
    background: BackgroundTasks,
    x_telegram_bot_api_secret_token: Optional[str] = Header(default=None),
):
    if config.WEBHOOK_SECRET and not hmac.compare_digest(
            x_telegram_bot_api_secret_token or "", config.WEBHOOK_SECRET):
        raise HTTPException(status_code=403, detail="forbidden")
    update = await request.json()
    background.add_task(bot.handle_update, update)  # رد سريع لتيليجرام ثم معالجة بالخلفية
    return {"ok": True}
