import os
import re
import subprocess
from telegram import Update
from telegram import InlineKeyboardButton
from telegram import InlineKeyboardMarkup
from telegram.ext import Application
from telegram.ext import CommandHandler
from telegram.ext import CallbackQueryHandler
from telegram.ext import MessageHandler
from telegram.ext import ContextTypes
from telegram.ext import filters

TOKEN = os.getenv("BOT_TOKEN")

def main_menu():
    kb = []
    kb.append([InlineKeyboardButton("Social Media Downloader", callback_data="downloader")])
    kb.append([InlineKeyboardButton("Master Editor", callback_data="master")])
    kb.append([InlineKeyboardButton("Help & Settings", callback_data="help")])
    return InlineKeyboardMarkup(kb)

def back_home():
    kb = []
    kb.append([InlineKeyboardButton("Back", callback_data="back")])
    kb.append([InlineKeyboardButton("Home", callback_data="home")])
    return InlineKeyboardMarkup(kb)

def find_link(text):
    m = re.search(r"https?://\S+", text)
    if m:
        return m.group(0)
    return None

def find_time(text):
    m = re.search(r"(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})", text)
    if m:
        return m.group(1), m.group(2)
    return None, None

def to_sec(t):
    p = t.split(":")
    if len(p) == 2:
        return int(p[0]) * 60 + int(p[1])
    return int(p[0]) * 3600 + int(p[1]) * 60 + int(p[2])

async def start(update, context):
    txt = "Podcast Studio Board\nFree\nPaste a video link or choose a tool.\nOwner: Muhammad Usman\nCutting ke liye: link 01:10 - 01:20"
    if update.callback_query:
        q = update.callback_query
        try:
            await q.edit_message_text(txt, reply_markup=main_menu())
        except:
            await q.message.reply_text(txt, reply_markup=main_menu())
        return
    await update.message.reply_text(txt, reply_markup=main_menu())

async def on_button(update, context):
    q = update.callback_query
    await q.answer()
    data = q.data
    if data == "back":
        await start(update, context)
        return
    if data == "home":
        await start(update, context)
        return
    if data == "downloader":
        await q.edit_message_text("Social Media Downloader\nLink bhejo.", reply_markup=back_home())
        return
    if data == "master":
        await q.edit_message_text("Master Editor\nLink + Time bhejo.\nJaise: link 01:10 - 01:20", reply_markup=back_home())
        return
    if data == "help":
        await q.edit_message_text("Help & Settings", reply_markup=back_home())
        return

async def on_message(update, context):
    text = update.message.text or ""
    link = find_link(text)
    if not link:
        await update.message.reply_text("Link bhejo.", reply_markup=main_menu())
        return
    s, e = find_time(text)
    await update.message.reply_text("Downloading... 10%")
    try:
        for f in os.listdir("/tmp"):
            if f.startswith("down.") or f.startswith("cut."):
                try:
                    os.remove(os.path.join("/tmp", f))
                except:
                    pass
        out = "/tmp/down.%(ext)s"
        cmd = ["yt-dlp", "-f", "mp4", "-o", out, link]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            await update.message.reply_text("Download fail ho gaya. Link dobara bhejo.")
            return
        files = []
        for f in os.listdir("/tmp"):
            if f.startswith("down."):
                files.append(os.path.join("/tmp", f))
        if not files:
            await update.message.reply_text("File nahi mili.")
            return
        src = files[0]
        if s and e:
            await update.message.reply_text("Cutting...")
            dur = to_sec(e) - to_sec(s)
            cut = "/tmp/cut.mp4"
            c2 = ["ffmpeg", "-y", "-ss", s, "-i", src, "-t", str(dur), "-c:v", "libx264", "-c:a", "aac", cut]
            r2 = subprocess.run(c2, capture_output=True, text=True, timeout=300)
            if r2.returncode != 0:
                await update.message.reply_text("Cutting fail ho gayi.")
                return
            src = cut
        else:
            await update.message.reply_text("Downloading... 100%")
        with open(src, "rb") as v:
            await update.message.reply_video(video=v)
        for f in os.listdir("/tmp"):
            if f.startswith("down.") or f.startswith("cut."):
                try:
                    os.remove(os.path.join("/tmp", f))
                except:
                    pass
    except Exception as ex:
        await update.message.reply_text("Error: " + str(ex))

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
