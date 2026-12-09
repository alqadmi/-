"""إعدادات المشروع: كل شيء يُقرأ من متغيرات البيئة (Render > Environment)."""
import os


def _env(name: str, default: str = "") -> str:
    v = os.getenv(name)
    return v.strip() if v and v.strip() else default


def _int(name: str, default: int) -> int:
    try:
        return int(_env(name, str(default)))
    except ValueError:
        return default


# ── أساسية ──────────────────────────────────────────────
TELEGRAM_BOT_TOKEN = _env("TELEGRAM_BOT_TOKEN")
ADMIN_CHAT_ID = _env("ADMIN_CHAT_ID")
WEBHOOK_SECRET = _env("WEBHOOK_SECRET")  # حروف وأرقام و _ و - فقط
SUPABASE_URL = _env("SUPABASE_URL")
SUPABASE_KEY = _env("SUPABASE_KEY")  # يُفضّل service_role (على السيرفر فقط)
ANTHROPIC_API_KEY = _env("ANTHROPIC_API_KEY")
CLAUDE_MODEL = _env("CLAUDE_MODEL", "claude-haiku-5-5")  # قابل للتغيير بدون تعديل الكود

# رابط الويب هوك (Render يوفّر RENDER_EXTERNAL_URL تلقائياً)
WEBHOOK_BASE_URL = _env("WEBHOOK_BASE_URL")
RENDER_EXTERNAL_URL = _env("RENDER_EXTERNAL_URL")

# ── اختيارية (Meta) ─────────────────────────────────────
META_ACCESS_TOKEN = _env("META_ACCESS_TOKEN")
FB_PAGE_ID = _env("FB_PAGE_ID")
IG_BUSINESS_ID = _env("IG_BUSINESS_ID")
META_API_VERSION = _env("META_API_VERSION", "v21.0")
# مقاييس Meta تتغير أحياناً، لذلك يمكن تغييرها من البيئة
FB_REACH_METRIC = _env("FB_REACH_METRIC", "page_total_media_view_unique")
IG_REACH_METRIC = _env("IG_REACH_METRIC", "reach")

# ── هوية الصفحة والمراحل ────────────────────────────────
BRAND_NAME = _env("BRAND_NAME", "صفحتنا")
DEFAULT_STAGE = _env("DEFAULT_STAGE", "audience_building")
STAGE_SWITCH_FOLLOWERS = _int("STAGE_SWITCH_FOLLOWERS", 1000)  # عتبة اقتراح الانتقال لمرحلة البيع
TIMEZONE = _env("TIMEZONE", "Asia/Riyadh")  # يحدد بداية اليوم الجديد وتجدد النقاط

# ── نظام النقاط اليومية المتجددة ────────────────────────
DAILY_POINTS_LIMIT = _int("DAILY_POINTS_LIMIT", 100)
COST_POST = _int("COST_POST", 10)          # توليد منشور
COST_ANALYSIS = _int("COST_ANALYSIS", 15)  # تحليل ومراقبة الحسابات
COST_REVIEW = _int("COST_REVIEW", 5)       # مراجعة/تحسين نص


def missing_required() -> list:
    names = ["TELEGRAM_BOT_TOKEN", "ADMIN_CHAT_ID", "WEBHOOK_SECRET",
             "SUPABASE_URL", "SUPABASE_KEY", "ANTHROPIC_API_KEY"]
    return [n for n in names if not globals().get(n)]
