import os, re, asyncio, subprocess, uuid, json, urllib.request, urllib.parse
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")

def to_sec(t):
    p = [int(x) for x in t.split(":")]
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

def main_menu():
    kb = [
        [InlineKeyboardButton("🎬 Master Editor", callback_data="editor")],
        [InlineKeyboardButton("⬇️ Downloader", callback_data="down")],
        [InlineKeyboardButton("🌐 Translate", callback_data="trans")],
        [InlineKeyboardButton("✂️ YouTube + Timestamp", callback_data="yt")]
    ]
    return InlineKeyboardMarkup(kb)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Welcome! Kya karna hai? Neeche se chuno.", reply_markup=main_menu())

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "editor":
        kb = [
            [InlineKeyboardButton("📺 YouTube + Timestamp", callback_data="yt")],
            [InlineKeyboardButton("⬇️ Downloader", callback_data="down")],
            [InlineKeyboardButton("🌐 Translate", callback_data="trans")],
            [InlineKeyboardButton("🔙 Back", callback_data="back")]
        ]
        await q.edit_message_text("Master Editor - Konsa kaam karna hai?", reply_markup=InlineKeyboardMarkup(kb))
    elif q.data == "yt":
        context.user_data["mode"] = "yt"
        await q.edit_message_text("YouTube link + time bhejo.\nExample:\nhttps://youtu.be/V1ZG3zjf6Q0 01:10 - 01:20\n\n🔙 ke liye /start likho")
    elif q.data == "down":
        context.user_data["mode"] = "down"
        await q.edit_message_text("Downloader: Sirf YouTube link bhejo, bina time ke.\nExample:\nhttps://youtu.be/V1ZG3zjf6Q0\n\n🔙 ke liye /start likho")
    elif q.data == "trans":
        context.user_data["mode"] = "trans"
        await q.edit_message_text("Translate: Jo text translate karna hai, wo bhejo.\nExample:\nHello how are you\n\n🔙 ke liye /start likho")
    elif q.data == "back":
        context.user_data.clear()
        await q.edit_message_text("Welcome! Kya karna hai? Neeche se chuno.", reply_markup=main_menu())

def download_yt(url, out):
    cmd = ["yt-dlp", "--update-to", "nightly", "-f", "18/best[ext=mp4]/best", "--impersonate", "chrome", "--user-agent", "Mozilla/5.0", "-o", out, url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    return r.returncode == 0

def trim_video(inp, out, s, e):
    cmd = ["ffmpeg", "-y", "-ss", str(s), "-to", str(e), "-i", inp, "-c", "copy", out]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        cmd2 = ["ffmpeg", "-y", "-ss", str(s), "-to", str(e), "-i", inp, "-c:v", "libx264", "-c:a", "aac", out]
        r = subprocess.run(cmd2, capture_output=True, text=True, timeout=300)
    return r.returncode == 0

def translate_text(text):
    try:
        q = urllib.parse.quote(text)
        url = f"https://api.mymemory.translated.net/get?q={q}&langpair=en|ur"
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode())
            return data["responseData"]["translatedText"]
    except Exception as e:
        return None

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    text = update.message.text or ""
    if mode == "trans":
        msg = await update.message.reply_text("Status: Translating...")
        tr = await asyncio.to_thread(translate_text, text)
        if tr:
            await msg.edit_text(f"English:\n{text}\n\nUrdu:\n{tr}")
        else:
            await msg.edit_text("Translate nahi hua, dobara try karo.")
        return
    if mode not in ["yt", "down"]:
        await update.message.reply_text("Pehle /start likho aur button dabao.")
        return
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
            await msg.edit_text("Status: Failed - Video download nahi hui. Dusri video try karo.")
            return
        if mode == "down":
            await msg.edit_text("Status: Uploading...")
            await update.message.reply_video(video=open(raw, "rb"), caption="Downloader Done!")
            await msg.delete()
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
