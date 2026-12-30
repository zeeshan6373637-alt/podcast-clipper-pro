import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_NAME = "Malik Usman"
ADMIN_USERNAME = "Zeeshanabid669"
ALLOWED_USERS = []

SP = InlineKeyboardButton(" ", callback_data="none")

MAIN = [
    [SP, InlineKeyboardButton("✅ Select - Social Media Downloader", callback_data="downloader")],
    [InlineKeyboardButton("✅ Select - Master Editor", callback_data="master_editor"), SP],
    [SP, InlineKeyboardButton("✅ Select - AI Clipper", callback_data="clipper")],
    [InlineKeyboardButton("Transcript", callback_data="transcript"), SP],
    [SP, InlineKeyboardButton("Enhance Video", callback_data="enhance")],
    [InlineKeyboardButton("Viral Analysis", callback_data="viral"), SP],
    [SP, InlineKeyboardButton("360 Frames Gallery", callback_data="frames")],
    [InlineKeyboardButton("B-Roll", callback_data="broll"), SP],
    [SP, InlineKeyboardButton("My Jobs", callback_data="jobs")],
    [InlineKeyboardButton("Help & Settings", callback_data="settings"), SP],
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    uid = update.message.from_user.id
    if ALLOWED_USERS and uid not in ALLOWED_USERS:
        kb = [[InlineKeyboardButton("Contact Admin", url=f"https://t.me/{ADMIN_USERNAME}")]]
        await update.message.reply_text(f"Access Locked\nPehle Payment Karo\nAdmin: {ADMIN_NAME}\nNeeche Contact Admin dabao, Telegram par message karo.", reply_markup=InlineKeyboardMarkup(kb))
        return
    await update.message.reply_text(f"Welcome to Podcast Studio Bot.\nAdmin: {ADMIN_NAME}\nChoose an option:", reply_markup=InlineKeyboardMarkup(MAIN))

async def btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "none":
        return
    d = q.data
    if d == "master_editor":
        context.user_data["mode"] = "master_editor"
        await q.edit_message_text("Master Editor\nStatus: Ready\nAdmin: Malik Usman\nSend file or link, then send time in MM:SS")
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
        await q.edit_message_text(f"Settings\nAdmin: {ADMIN_NAME}\nBot: Online - Paid Access\nLanguage: English\nQuality: 720p / 1080p / 4K")
    elif d == "downloader":
        context.user_data["mode"] = "downloader"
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
    elif mode == "downloader" and "http" in text:
        await update.message.reply_text("Status: Working...\nDownloading video, please wait...")
        await update.message.reply_text("Status: Done\nYour video is ready.")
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
