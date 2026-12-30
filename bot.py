import os, re, asyncio, subprocess, uuid
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()]

def to_sec(t):
    p = t.split(":")
    p = [int(x) for x in p]
    if len(p) == 2:
        return p[0]*60 + p[1]
    return p[0]*3600 + p[1]*60 + p[2]

def parse_link_time(text):
    m = re.search(r"(https?://\S+)", text)
    url = m.group(1) if m else ""
    url = url.split("?")[0].split("&")[0]
    if "youtu.be/" in url or "youtube.com/watch" in url:
        vid = re.search(r"([A-Za-z0-9_-]{11})", url)
        if vid:
            url = "https://youtu.be/" + vid.group(1)
    times = re.findall(r"(\d{1,2}:\d{2}(?::\d{2})?)", text)
    s = to_sec(times[0]) if len(times) > 0 else 0
    e = to_sec(times[1]) if len(times) > 1 else s + 60
    return url, s, e

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("🎬 Master Editor", callback_data="editor")]]
    await update.message.reply_text("Welcome! Master Editor dabao.", reply_markup=InlineKeyboardMarkup(kb))

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "editor":
        kb = [[InlineKeyboardButton("📺 YouTube + Timestamp", callback_data="yt")]]
        await q.edit_message_text("Konsa kaam karna hai?", reply_markup=InlineKeyboardMarkup(kb))
    elif q.data == "yt":
        context.user_data["mode"] = "yt"
        await q.edit_message_text("YouTube link + time bhejo.\nExample:\nhttps://youtu.be/VIDEO_ID 01:10 - 01:20")

def download_yt(url, out):
    cmd = ["yt-dlp", "-f", "best[height<=720][ext=mp4]/best[ext=mp4]/best", "-o", out, url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    return r.returncode == 0

def trim_video(inp, out, s, e):
    cmd = ["ffmpeg", "-y", "-ss", str(s), "-to", str(e), "-i", inp, "-c", "copy", out]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        cmd2 = ["ffmpeg", "-y", "-ss", str(s), "-to", str(e), "-i", inp, "-c:v", "libx264", "-c:a", "aac", out]
        r = subprocess.run(cmd2, capture_output=True, text=True, timeout=300)
    return r.returncode == 0

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("mode") != "yt":
        return
    text = update.message.text or ""
    url, s, e = parse_link_time(text)
    if not url:
        await update.message.reply_text("Link sahi nahi hai. Dobara bhejo.")
        return
    msg = await update.message.reply_text("Status: Working...")
    uid = str(uuid.uuid4())[:8]
    raw = f"/tmp/raw_{uid}.mp4"
    cut = f"/tmp/cut_{uid}.mp4"
    try:
        ok = await asyncio.to_thread(download_yt, url, raw)
        if not ok or not os.path.exists(raw):
            await msg.edit_text("Status: Failed - Video download nahi hui.")
            return
        ok2 = await asyncio.to_thread(trim_video, raw, cut, s, e)
        if not ok2 or not os.path.exists(cut):
            await msg.edit_text("Status: Failed - Trim nahi hua.")
            return
        await msg.edit_text("Status: Uploading...")
        await update.message.reply_video(video=open(cut, "rb"), caption=f"Done! {s}s - {e}s")
        await msg.delete()
    except Exception as ex:
        await msg.edit_text(f"Status: Failed - {str(ex)[:100]}")
    finally:
        for f in [raw, cut]:
            try:
                if os.path.exists(f):
                    os.remove(f)
            except:
                pass

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_msg))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
