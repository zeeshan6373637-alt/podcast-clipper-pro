import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")

MAIN = [
    [InlineKeyboardButton("Social Media Downloader", callback_data="downloader")],
    [InlineKeyboardButton("Master Editor", callback_data="master_editor")],
    [InlineKeyboardButton("AI Clipper", callback_data="clipper")],
    [InlineKeyboardButton("Transcript", callback_data="transcript")],
    [InlineKeyboardButton("Enhance Video", callback_data="enhance")],
    [InlineKeyboardButton("Viral Analysis", callback_data="viral")],
    [InlineKeyboardButton("360 Frames Gallery", callback_data="frames")],
    [InlineKeyboardButton("B-Roll", callback_data="broll")],
    [InlineKeyboardButton("My Jobs", callback_data="jobs")],
    [InlineKeyboardButton("Help & Settings", callback_data="settings")],
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Welcome to Podcast Studio Bot.\nChoose an option:", reply_markup=InlineKeyboardMarkup(MAIN))

async def btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    d = q.data
    if d == "master_editor":
        context.user_data["mode"] = "master_editor"
        await q.edit_message_text("Master Editor\nStatus: Ready\nSend file or link, then send time in MM:SS")
    elif d == "clipper":
        context.user_data["mode"] = "clipper"
        await q.edit_message_text("AI Clipper\nStatus: Ready\nSend video or link.")
    elif d == "transcript":
        context.user_data["mode"] = "transcript"
        await q.edit_message_text("Transcript\nStatus: Ready\nSend video / audio / link.")
    elif d == "enhance":
        context.user_data["mode"] = "enhance"
        await q.edit_message_text("Enhance Video\nStatus: Ready\nSend video.")
    elif d == "viral":
        await q.edit_message_text("Viral Analysis\nStatus: Ready\nSend video for analysis.")
    elif d == "frames":
        await q.edit_message_text("360 Frames Gallery\nStatus: Ready\nChoose Layout -> Style -> Photo")
    elif d == "broll":
        await q.edit_message_text("B-Roll\nStatus: Ready\nSend video, then Add B-Roll.")
    elif d == "jobs":
        await q.edit_message_text("My Jobs\nStatus: No jobs yet")
    elif d == "settings":
        await q.edit_message_text("Settings\nLanguage: English\nQuality: 720p / 1080p / 4K")
    elif d == "downloader":
        await q.edit_message_text("Social Media Downloader\nStatus: Ready\nSend TikTok / Instagram / YouTube / Facebook link.")
    elif d == "back":
        await q.edit_message_text("Choose an option:", reply_markup=InlineKeyboardMarkup(MAIN))

async def msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode", "")
    text = update.message.text or ""
    if mode == "master_editor" and ":" in text:
        await update.message.reply_text(f"Status: Working...\nTime received: {text}\nTrimming video, please wait...")
        await update.message.reply_text("Status: Done\nYour video is ready.")
    elif mode == "master_editor":
        await update.message.reply_text("Status: Working...\nFile received. Now send time like 01:30")
    else:
        await update.message.reply_text("Send /start and choose an option.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(btn))
    app.add_handler(MessageHandler(filters.TEXT | filters.VIDEO | filters.Document.ALL | filters.AUDIO, msg))
    app.run_polling()

if __name__ == "__main__":
    main()
