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
        kb = [[InlineKeyboardButton("Send Full File", callback_data="me_full")],[InlineKeyboardButton("File + Timestamp", callback_data="me_ts")],[InlineKeyboardButton("YouTube + Timestamp", callback_data="me_yt")],[InlineKeyboardButton("Back", callback_data="back")]]
        await q.edit_message_text("Master Editor\nSend file or link, then send time in MM:SS or HH:MM:SS", reply_markup=InlineKeyboardMarkup(kb))
    elif d == "clipper":
        context.user_data["mode"] = "clipper"
        await q.edit_message_text("AI Clipper\nSend video or link.\nTarget: TikTok / Reels / Shorts\nClips: 1-10\nLength: 15s / 30s / 45s / 60s")
    elif d == "transcript":
        context.user_data["mode"] = "transcript"
        await q.edit_message_text("Transcript\nSend video / audio / link.\nFormat: TXT / SRT / PDF")
    elif d == "enhance":
        context.user_data["mode"] = "enhance"
        await q.edit_message_text("Enhance Video\nSend video.\nQuality: 720p / 1080p / 4K")
    elif d == "viral":
        await q.edit_message_text("Viral Analysis\nScore: Hook 30 + Emotion 25 + Pacing 20 + Loop 15 + Share 10 = 100\n80+ = High Viral")
    elif d == "frames":
        await q.edit_message_text("360 Frames Gallery\n12 Layouts x 30 Styles = 360 Frames\nChoose Layout -> Choose Style -> Send Photo -> Preview -> Apply")
    elif d == "broll":
        await q.edit_message_text("B-Roll\nSend video, then Add B-Roll.\nStart Time MM:SS\nDuration: 3s / 5s / 10s")
    elif d == "jobs":
        await q.edit_message_text("My Jobs\nPending / Processing / Done / Failed")
    elif d == "settings":
        await q.edit_message_text("Settings\nLanguage: English\nDefault Quality: 720p / 1080p / 4K")
    elif d == "downloader":
        await q.edit_message_text("Social Media Downloader\nSend TikTok / Instagram / YouTube / Facebook link.")
    elif d == "back":
        await q.edit_message_text("Choose an option:", reply_markup=InlineKeyboardMarkup(MAIN))

async def msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode", "")
    text = update.message.text or ""
    if mode == "master_editor" and ":" in text:
        await update.message.reply_text(f"Time received: {text}\nTools: Trim / Crop / Speed / Volume\nThen: Preview -> Apply -> Export")
    elif mode == "master_editor":
        await update.message.reply_text("File received. Now send time like 01:30")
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
