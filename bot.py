import os
import asyncio
import logging
from datetime import datetime, time
import pytz
from telegram import Bot, Update
from telegram.ext import Application, CommandHandler, ContextTypes
import aiohttp

# ─── CONFIG ────────────────────────────────────────────────────────────────────
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "YOUR_BOT_TOKEN_HERE")
CHAT_ID        = os.environ.get("CHAT_ID", "YOUR_CHAT_ID_HERE")
CMC_API_KEY    = os.environ.get("CMC_API_KEY", "")     # CoinMarketCap (free)
ALPHA_API_KEY  = os.environ.get("ALPHA_API_KEY", "")   # AlphaVantage (free)
NEWS_API_KEY   = os.environ.get("NEWS_API_KEY", "")    # NewsAPI (free)
WIB            = pytz.timezone("Asia/Jakarta")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ─── CRYPTO DATA ───────────────────────────────────────────────────────────────
async def get_crypto_data():
    """Ambil harga & % perubahan top crypto dari CoinGecko (GRATIS, tanpa API key)"""
    url = (
        "https://api.coingecko.com/api/v3/coins/markets"
        "?vs_currency=usd"
        "&ids=bitcoin,ethereum,binancecoin,solana,ripple,cardano,avalanche-2,polkadot"
        "&order=market_cap_desc&sparkline=false&price_change_percentage=24h"
    )
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(url, timeout=aiohttp.ClientTimeout(total=15)) as r:
                if r.status == 200:
                    return await r.json()
    except Exception as e:
        logger.error(f"Crypto data error: {e}")
    return []

async def get_crypto_fear_greed():
    """Ambil Fear & Greed Index dari Alternative.me (GRATIS)"""
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(
                "https://api.alternative.me/fng/?limit=1",
                timeout=aiohttp.ClientTimeout(total=10)
            ) as r:
                if r.status == 200:
                    data = await r.json()
                    return data["data"][0]
    except Exception as e:
        logger.error(f"Fear greed error: {e}")
    return None

# ─── US STOCK DATA ──────────────────────────────────────────────────────────────
async def get_us_stocks():
    """Ambil data saham US dari Yahoo Finance unofficial API (GRATIS)"""
    symbols = {
        "^GSPC": "S&P 500",
        "^IXIC": "NASDAQ",
        "^DJI":  "Dow Jones",
        "NVDA":  "NVIDIA",
        "AAPL":  "Apple",
        "MSFT":  "Microsoft",
        "TSLA":  "Tesla",
        "AMZN":  "Amazon",
    }
    results = {}
    headers = {"User-Agent": "Mozilla/5.0"}
    async with aiohttp.ClientSession() as session:
        for sym, name in symbols.items():
            try:
                url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=2d"
                async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as r:
                    if r.status == 200:
                        data = await r.json()
                        meta = data["chart"]["result"][0]["meta"]
                        price  = meta.get("regularMarketPrice", 0)
                        prev   = meta.get("previousClose", price)
                        change = ((price - prev) / prev * 100) if prev else 0
                        results[sym] = {
                            "name":   name,
                            "price":  price,
                            "change": change,
                        }
            except Exception as e:
                logger.error(f"US stock {sym} error: {e}")
    return results

# ─── IDX / IHSG DATA ────────────────────────────────────────────────────────────
async def get_idx_stocks():
    """Ambil data saham IDX dari Yahoo Finance (GRATIS)"""
    symbols = {
        "^JKSE":    "IHSG",
        "BBCA.JK":  "BCA",
        "BBRI.JK":  "BRI",
        "TLKM.JK":  "Telkom",
        "ASII.JK":  "Astra",
        "BMRI.JK":  "Mandiri",
        "GOTO.JK":  "GoTo",
        "BYAN.JK":  "Bayan Res.",
    }
    results = {}
    headers = {"User-Agent": "Mozilla/5.0"}
    async with aiohttp.ClientSession() as session:
        for sym, name in symbols.items():
            try:
                url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=2d"
                async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as r:
                    if r.status == 200:
                        data = await r.json()
                        meta = data["chart"]["result"][0]["meta"]
                        price  = meta.get("regularMarketPrice", 0)
                        prev   = meta.get("previousClose", price)
                        change = ((price - prev) / prev * 100) if prev else 0
                        results[sym] = {
                            "name":   name,
                            "price":  price,
                            "change": change,
                        }
            except Exception as e:
                logger.error(f"IDX stock {sym} error: {e}")
    return results

# ─── NEWS ───────────────────────────────────────────────────────────────────────
async def get_market_news():
    """Ambil berita pasar terkini dari GNews API (GRATIS, 100 req/hari)"""
    headlines = []
    try:
        queries = ["stock market today", "crypto bitcoin today", "IHSG saham hari ini"]
        async with aiohttp.ClientSession() as s:
            for q in queries:
                url = f"https://gnews.io/api/v4/search?q={q}&lang=en&max=2&token=GNEWS_FREE_DEMO"
                async with s.get(url, timeout=aiohttp.ClientTimeout(total=8)) as r:
                    if r.status == 200:
                        data = await r.json()
                        for art in data.get("articles", []):
                            headlines.append(art.get("title", ""))
    except Exception as e:
        logger.error(f"News error: {e}")
    return headlines[:6]

# ─── SIGNAL ENGINE ──────────────────────────────────────────────────────────────
def generate_signal(change_pct: float, asset_type: str = "general") -> dict:
    """
    Logika sinyal sederhana berbasis momentum & perubahan harga.
    Ini bukan financial advice — selalu konfirmasi dengan analisis Anda sendiri.
    """
    if change_pct >= 3.0:
        return {"signal": "🟢 BELI KUAT", "action": "Momentum bullish kuat. Pertimbangkan entry.", "strength": "STRONG BUY"}
    elif change_pct >= 1.0:
        return {"signal": "🟡 BELI", "action": "Tren positif. Bisa akumulasi bertahap.", "strength": "BUY"}
    elif change_pct >= -1.0:
        return {"signal": "⚪ TAHAN", "action": "Sideways. Tunggu konfirmasi arah.", "strength": "HOLD"}
    elif change_pct >= -3.0:
        return {"signal": "🟠 HATI-HATI", "action": "Tekanan turun. Pertimbangkan reduce posisi.", "strength": "CAUTION"}
    else:
        return {"signal": "🔴 JUAL/HINDARI", "action": "Penurunan tajam. Keluar atau stop loss.", "strength": "SELL"}

def fear_greed_advice(value: int) -> str:
    if value <= 24:
        return "😱 EXTREME FEAR — Potensi peluang beli jangka panjang (contrarian)"
    elif value <= 44:
        return "😰 FEAR — Pasar hati-hati. Akumulasi bertahap bisa dilakukan"
    elif value <= 55:
        return "😐 NEUTRAL — Tunggu katalis jelas sebelum masuk besar"
    elif value <= 75:
        return "😏 GREED — Hati-hati, pertimbangkan ambil profit sebagian"
    else:
        return "🤑 EXTREME GREED — Pasar overbought! Kurangi posisi, siapkan cash"

# ─── MESSAGE BUILDERS ───────────────────────────────────────────────────────────
async def build_morning_report() -> str:
    now   = datetime.now(WIB)
    today = now.strftime("%A, %d %B %Y")

    crypto_data = await get_crypto_data()
    fg_data     = await get_crypto_fear_greed()
    us_stocks   = await get_us_stocks()
    idx_stocks  = await get_idx_stocks()

    lines = []
    lines.append(f"🌅 *MORNING BRIEFING — {today}*")
    lines.append(f"⏰ Update: {now.strftime('%H:%M')} WIB")
    lines.append("━━━━━━━━━━━━━━━━━━━━━━━")

    # ── Fear & Greed
    if fg_data:
        fg_val  = int(fg_data["value"])
        fg_name = fg_data["value_classification"]
        lines.append(f"\n🧠 *SENTIMEN PASAR CRYPTO*")
        lines.append(f"Fear & Greed Index: *{fg_val}/100* — _{fg_name}_")
        lines.append(fear_greed_advice(fg_val))
        lines.append("")

    # ── Crypto
    if crypto_data:
        lines.append("₿ *TOP CRYPTO — SINYAL HARI INI*")
        for coin in crypto_data[:6]:
            chg    = coin.get("price_change_percentage_24h", 0) or 0
            sig    = generate_signal(chg)
            price  = coin["current_price"]
            symbol = coin["symbol"].upper()
            name   = coin["name"]
            arrow  = "📈" if chg >= 0 else "📉"
            lines.append(
                f"{arrow} *{symbol}* ({name})\n"
                f"   💵 ${price:,.2f}  |  {chg:+.2f}%\n"
                f"   {sig['signal']} — {sig['action']}"
            )
        lines.append("")

    # ── US Stocks
    if us_stocks:
        lines.append("🇺🇸 *PASAR US — SINYAL HARI INI*")
        for sym, d in us_stocks.items():
            chg   = d["change"]
            sig   = generate_signal(chg)
            price = d["price"]
            name  = d["name"]
            arrow = "📈" if chg >= 0 else "📉"
            fmt   = f"${price:,.2f}" if price < 100000 else f"${price:,.0f}"
            lines.append(
                f"{arrow} *{name}* ({sym})\n"
                f"   💵 {fmt}  |  {chg:+.2f}%\n"
                f"   {sig['signal']} — {sig['action']}"
            )
        lines.append("")

    # ── IDX / IHSG
    if idx_stocks:
        lines.append("🇮🇩 *SAHAM IDX/IHSG — SINYAL HARI INI*")
        for sym, d in idx_stocks.items():
            chg   = d["change"]
            sig   = generate_signal(chg)
            price = d["price"]
            name  = d["name"]
            arrow = "📈" if chg >= 0 else "📉"
            fmt   = f"Rp {price:,.0f}" if ".JK" in sym else f"{price:,.2f}"
            lines.append(
                f"{arrow} *{name}* ({sym})\n"
                f"   💰 {fmt}  |  {chg:+.2f}%\n"
                f"   {sig['signal']} — {sig['action']}"
            )
        lines.append("")

    # ── Footer
    lines.append("━━━━━━━━━━━━━━━━━━━━━━━")
    lines.append("⚠️ _Ini bukan financial advice. Selalu lakukan riset mandiri sebelum berinvestasi._")
    lines.append("\n📌 Perintah: /now /crypto /us /idx /help")

    return "\n".join(lines)


async def build_quick_crypto() -> str:
    crypto_data = await get_crypto_data()
    fg_data     = await get_crypto_fear_greed()
    now         = datetime.now(WIB)

    lines = [f"₿ *CRYPTO UPDATE — {now.strftime('%H:%M WIB')}*", ""]

    if fg_data:
        fg_val = int(fg_data["value"])
        lines.append(f"🧠 Fear & Greed: *{fg_val}* — _{fg_data['value_classification']}_")
        lines.append(fear_greed_advice(fg_val))
        lines.append("")

    for coin in crypto_data:
        chg   = coin.get("price_change_percentage_24h", 0) or 0
        sig   = generate_signal(chg)
        arrow = "📈" if chg >= 0 else "📉"
        lines.append(
            f"{arrow} *{coin['symbol'].upper()}* — ${coin['current_price']:,.2f} "
            f"({chg:+.2f}%) {sig['signal']}"
        )
    return "\n".join(lines)


async def build_quick_us() -> str:
    data = await get_us_stocks()
    now  = datetime.now(WIB)
    lines = [f"🇺🇸 *US MARKET — {now.strftime('%H:%M WIB')}*", ""]
    for sym, d in data.items():
        chg   = d["change"]
        sig   = generate_signal(chg)
        arrow = "📈" if chg >= 0 else "📉"
        price = d["price"]
        fmt   = f"${price:,.2f}" if price < 100000 else f"${price:,.0f}"
        lines.append(
            f"{arrow} *{d['name']}* {fmt} ({chg:+.2f}%) {sig['signal']}"
        )
    return "\n".join(lines)


async def build_quick_idx() -> str:
    data = await get_idx_stocks()
    now  = datetime.now(WIB)
    lines = [f"🇮🇩 *IDX/IHSG — {now.strftime('%H:%M WIB')}*", ""]
    for sym, d in data.items():
        chg   = d["change"]
        sig   = generate_signal(chg)
        arrow = "📈" if chg >= 0 else "📉"
        price = d["price"]
        fmt   = f"Rp {price:,.0f}" if ".JK" in sym else f"{price:,.2f}"
        lines.append(
            f"{arrow} *{d['name']}* {fmt} ({chg:+.2f}%) {sig['signal']}"
        )
    return "\n".join(lines)


# ─── COMMAND HANDLERS ───────────────────────────────────────────────────────────
async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 *Selamat datang di Investment Signal Bot!*\n\n"
        "Bot ini akan mengirimkan analisis pasar otomatis setiap hari.\n\n"
        "📌 *Perintah tersedia:*\n"
        "/now — Laporan lengkap sekarang\n"
        "/crypto — Update crypto saja\n"
        "/us — Update saham US saja\n"
        "/idx — Update saham IDX/IHSG saja\n"
        "/help — Bantuan\n\n"
        "⏰ *Jadwal otomatis:*\n"
        "• 07:00 WIB — Morning Briefing\n"
        "• 12:00 WIB — Midday Update\n"
        "• 21:00 WIB — Evening Summary",
        parse_mode="Markdown"
    )

async def cmd_now(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Mengambil data pasar terkini...", parse_mode="Markdown")
    report = await build_morning_report()
    await update.message.reply_text(report, parse_mode="Markdown")

async def cmd_crypto(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Mengambil data crypto...", parse_mode="Markdown")
    report = await build_quick_crypto()
    await update.message.reply_text(report, parse_mode="Markdown")

async def cmd_us(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Mengambil data pasar US...", parse_mode="Markdown")
    report = await build_quick_us()
    await update.message.reply_text(report, parse_mode="Markdown")

async def cmd_idx(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Mengambil data IDX/IHSG...", parse_mode="Markdown")
    report = await build_quick_idx()
    await update.message.reply_text(report, parse_mode="Markdown")

async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *PANDUAN BOT*\n\n"
        "*/now* — Laporan lengkap + sinyal beli/jual semua aset\n"
        "*/crypto* — Harga & sinyal crypto saja (BTC, ETH, dll)\n"
        "*/us* — Sinyal saham US (S&P500, NASDAQ, NVDA, dll)\n"
        "*/idx* — Sinyal saham IDX Indonesia (IHSG, BBCA, dll)\n\n"
        "🟢 BELI KUAT = Naik > +3% dalam 24 jam\n"
        "🟡 BELI = Naik +1% ~ +3%\n"
        "⚪ TAHAN = -1% ~ +1%\n"
        "🟠 HATI-HATI = Turun -1% ~ -3%\n"
        "🔴 JUAL = Turun > -3%\n\n"
        "⚠️ _Sinyal ini berbasis momentum harga, bukan rekomendasi finansial profesional._",
        parse_mode="Markdown"
    )

# ─── SCHEDULED JOBS ─────────────────────────────────────────────────────────────
async def scheduled_report(context: ContextTypes.DEFAULT_TYPE):
    try:
        report = await build_morning_report()
        await context.bot.send_message(
            chat_id=CHAT_ID,
            text=report,
            parse_mode="Markdown"
        )
        logger.info("Scheduled report sent successfully.")
    except Exception as e:
        logger.error(f"Scheduled report error: {e}")

# ─── MAIN ───────────────────────────────────────────────────────────────────────
def main():
    if TELEGRAM_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("❌ Set TELEGRAM_TOKEN environment variable!")
        return
    if CHAT_ID == "YOUR_CHAT_ID_HERE":
        logger.error("❌ Set CHAT_ID environment variable!")
        return

    app = Application.builder().token(TELEGRAM_TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start",  cmd_start))
    app.add_handler(CommandHandler("now",    cmd_now))
    app.add_handler(CommandHandler("crypto", cmd_crypto))
    app.add_handler(CommandHandler("us",     cmd_us))
    app.add_handler(CommandHandler("idx",    cmd_idx))
    app.add_handler(CommandHandler("help",   cmd_help))

    # Scheduled jobs — WIB times
    jq = app.job_queue
    jq.run_daily(scheduled_report, time=time(0, 0, tzinfo=pytz.UTC),   name="morning")   # 07:00 WIB
    jq.run_daily(scheduled_report, time=time(5, 0, tzinfo=pytz.UTC),   name="midday")    # 12:00 WIB
    jq.run_daily(scheduled_report, time=time(14, 0, tzinfo=pytz.UTC),  name="evening")   # 21:00 WIB

    logger.info("🚀 Bot started successfully!")
    app.run_polling(allowed_updates=["message"])

if __name__ == "__main__":
    main()
