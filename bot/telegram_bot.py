import os
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

from .config import TELEGRAM_BOT_TOKEN
from .signal_engine import generate_signal
from .tracker import save_trade, get_stats
from .utils import get_local_time

# ================= SETTINGS =================
CURRENCIES = ["EUR_USD", "GBP_USD", "USD_JPY", "USD_CHF", "AUD_USD"]

TIMEZONES = ["PKT", "IST", "UK", "NY"]

trade_data = {"symbol": "EUR_USD", "timezone": "PKT"}

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ================= SESSION CONTROL =================
trade_count = 0
MAX_TRADES = 10
COOLDOWN = False
last_signal = None


# ================= BOT =================
def create_app():
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    return app


# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global trade_count, COOLDOWN

    trade_count = 0
    COOLDOWN = False

    img = os.path.join(BASE_DIR, "assets", "session-start.png")

    caption = (
        "🚀 SESSION STARTED\n"
        "📊 10 Trades Limit\n"
        "⏳ After 10 trades → 30 min cooldown"
    )

    keyboard = [
        [InlineKeyboardButton("💱 Currency", callback_data="currency")],
        [InlineKeyboardButton("⏰ Timezone", callback_data="tz")],
        [InlineKeyboardButton("📊 Signal", callback_data="signal")]
    ]

    with open(img, "rb") as f:
        await update.message.reply_photo(f, caption=caption, reply_markup=InlineKeyboardMarkup(keyboard))


# ================= BUTTONS =================
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global trade_count, COOLDOWN, last_signal

    q = update.callback_query
    await q.answer()

    if q.data == "currency":
        keys = [[InlineKeyboardButton(c, callback_data=f"set_{c}")] for c in CURRENCIES]
        await q.message.reply_text("Select Currency:", reply_markup=InlineKeyboardMarkup(keys))
        return

    if q.data.startswith("set_"):
        trade_data["symbol"] = q.data.replace("set_", "")
        await q.message.reply_text(f"✅ {trade_data['symbol']}")
        return

    if q.data == "tz":
        keys = [[InlineKeyboardButton(t, callback_data=f"tz_{t}")] for t in TIMEZONES]
        await q.message.reply_text("Select Timezone:", reply_markup=InlineKeyboardMarkup(keys))
        return

    if q.data.startswith("tz_"):
        trade_data["timezone"] = q.data.replace("tz_", "")
        await q.message.reply_text(f"⏰ {trade_data['timezone']}")
        return

    if q.data == "signal":
        await send_signal(q, context)
        return

    if q.data in ["win", "loss"]:
        if last_signal:
            save_trade(last_signal, "WIN" if q.data == "win" else "LOSS")

        stats = get_stats()

        await q.message.reply_text(
            f"📊 RESULT: {q.data.upper()}\n"
            f"📈 Total: {stats['total']}\n"
            f"✅ Wins: {stats['wins']}\n"
            f"❌ Losses: {stats['losses']}"
        )


# ================= SIGNAL =================
async def send_signal(q, context):
    global trade_count, COOLDOWN, last_signal

    if COOLDOWN:
        await q.message.reply_text("⛔ COOLDOWN ACTIVE (30 min)")
        return

    if trade_count >= MAX_TRADES:
        COOLDOWN = True
        trade_count = 0

        img = os.path.join(BASE_DIR, "assets", "session-close.png")

        await q.message.reply_photo(
            photo=open(img, "rb"),
            caption="⛔ SESSION CLOSED\n⏳ 30 MIN REST STARTED"
        )

        asyncio.create_task(reset_cooldown())
        return

    sig = generate_signal(trade_data["symbol"])
    if not sig:
        await q.message.reply_text("⚠ Market weak / no signal")
        return

    last_signal = sig
    trade_count += 1

    img = os.path.join(BASE_DIR, "assets", "buy.png" if sig.direction == "BUY" else "sell.png")

    local_time = get_local_time(trade_data["timezone"])

    caption = (
        f"{'🟢 CALL ▲ BUY' if sig.direction=='BUY' else '🔴 PUT ▼ SELL'}\n\n"
        f"{sig.symbol}\n"
        f"{sig.confidence}% GOOD\n"
        f"📊 {sig.trend}\n"
        f"💰 {sig.price}\n\n"
        f"⏰ TIME: {local_time} ({trade_data['timezone']})\n"
        f"⚡ 20 SEC SIGNAL\n"
        f"📊 TRADE {trade_count}/{MAX_TRADES}"
    )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 NEXT SIGNAL", callback_data="signal")],
        [InlineKeyboardButton("✅ WIN", callback_data="win"),
         InlineKeyboardButton("❌ LOSS", callback_data="loss")]
    ])

    with open(img, "rb") as f:
        await context.bot.send_photo(q.message.chat.id, f, caption=caption, reply_markup=keyboard)


# ================= COOLDOWN =================
async def reset_cooldown():
    global COOLDOWN
    await asyncio.sleep(1800)
    COOLDOWN = False


# ================= RUN =================
def run_bot():
    app = create_app()
    print("🚀 BOT RUNNING...")
    app.run_polling()