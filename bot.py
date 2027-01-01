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

async def start(update, context):
    txt = "Podcast Studio Board\nFree\nPaste a video link or choose a tool.\nOwner: Muhammad Usman"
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
        await q.edit_message_text("Master Editor\nPehle file ya link bhejo.", reply_markup=back_home())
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
    await update.message.reply_text("Downloading... 10%")
    try:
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
        await update.message.reply_text("Downloading... 100%")
        with open(files[0], "rb") as v:
            await update.message.reply_video(video=v)
        for f in files:
            try:
                os.remove(f)
            except:
                pass
    except Exception as e:
        await update.message.reply_text("Error: " + str(e))

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
