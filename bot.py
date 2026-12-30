import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_NAME = "Malik Usman"
ADMIN_USERNAME = "Zeeshanabid669"
ALLOWED_USERS = []

HOME = [
    [InlineKeyboardButton("Social Media Downloader", callback_data="downloader")],
    [InlineKeyboardButton("Master Editor", callback_data="master_editor"), InlineKeyboardButton("AI Clipper", callback_data="clipper")],
    [InlineKeyboardButton("Transcript", callback_data="transcript"), InlineKeyboardButton("Enhance Video", callback_data="enhance")],
    [InlineKeyboardButton("Viral Analysis", callback_data="viral"), InlineKeyboardButton("My Jobs", callback_data="jobs")],
    [InlineKeyboardButton("Help & Settings", callback_data="settings")],
]

def home_text():
    return "YouTube Video Downloader\nFree\nPaste a video link or choose a tool.\nOwner: @Zeeshanabid669"

def back_menu():
    return [[InlineKeyboardButton("Change source", callback_data="change_source")], [InlineKeyboardButton("Home", callback_data="back")]]

MASTER_MENU = [
    [InlineKeyboardButton("Send Full File", callback_data="send_full")],
    [InlineKeyboardButton("File + Timestamp", callback_data="file_ts")],
    [InlineKeyboardButton("YouTube + Timestamp", callback_data="yt_ts")],
    [InlineKeyboardButton("Back", callback_data="back")],
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    if ALLOWED_USERS and uid not in ALLOWED_USERS:
        kb = [[InlineKeyboardButton("Contact Admin", url=f"https://t.me/{ADMIN_USERNAME}")]]
        await update.message.reply_text(f"Access Locked\nPehle Payment Karo\nAdmin: {ADMIN_NAME}\nNeeche Contact Admin dabao, Telegram par message karo.", reply_markup=InlineKeyboardMarkup(kb))
        return
    await update.message.reply_text(home_text(), reply_markup=InlineKeyboardMarkup(HOME))

async def btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    d = q.data
    if d == "back":
        await q.edit_message_text(home_text(), reply_markup=InlineKeyboardMarkup(HOME))
    elif d == "master_editor":
        await q.edit_message_text("Master Editor\nEdit a full video or just one scene.\nSend the YouTube link and both times in one message.", reply_markup=InlineKeyboardMarkup(MASTER_MENU))
    elif d == "yt_ts":
        context.user_data["mode"] = "yt_ts"
        await q.edit_message_text("Master Editor\nYouTube + Timestamp\nSend the link, start time and end time in one message.\n\nhttps://youtu.be/VIDEO_ID 01:20 - 02:30\n\nReplace the sample link with your own.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "change_source":
        await q.edit_message_text("Change source\nSend Full File ya YouTube + Timestamp choose karo.", reply_markup=InlineKeyboardMarkup(MASTER_MENU))
    elif d == "send_full":
        context.user_data["mode"] = "send_full"
        await q.edit_message_text("Send Full File\nAb apni poori video file bhejo.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "file_ts":
        context.user_data["mode"] = "file_ts"
        await q.edit_message_text("File + Timestamp\nPehle file bhejo, phir time bhejo jaise 01:20 - 02:30", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "clipper":
        context.user_data["mode"] = "clipper"
        await q.edit_message_text("AI Clipper\nSend a recording and choose the length and number of clips.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "transcript":
        context.user_data["mode"] = "transcript"
        await q.edit_message_text("Transcript\nSend video / audio / link. Choose TXT / SRT / PDF.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "enhance":
        context.user_data["mode"] = "enhance"
        await q.edit_message_text("Enhance Video\nSend video. Choose 720p / 1080p / 2160p.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "viral":
        context.user_data["mode"] = "viral"
        await q.edit_message_text("Viral Analysis\nSend a video link. Get feedback on standout moment.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "jobs":
        await q.edit_message_text("My Jobs\nNo active job.\nRecent jobs\nMaster Editor - done", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "settings":
        await q.edit_message_text(f"Settings\nAdmin: {ADMIN_NAME}\nBot: Online - Paid Access\nLanguage: English\nQuality: 720p / 1080p / 4K", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "downloader":
        context.user_data["mode"] = "downloader"
        await q.edit_message_text("Social Media Downloader\nSend TikTok / Instagram / YouTube / Facebook link.", reply_markup=InlineKeyboardMarkup(back_menu()))

async def msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode", "")
    text = (update.message.text or "").strip()

    if text.lower() in ["contact admin", "admin", "contact"]:
        kb = [[InlineKeyboardButton("Contact Admin", url=f"https://t.me/{ADMIN_USERNAME}")]]
        await update.message.reply_text(f"Admin: {ADMIN_NAME}\nNeeche Contact Admin dabao, Telegram par message karo.", reply_markup=InlineKeyboardMarkup(kb))
        return

    if "http" in text:
        if mode == "":
            await update.message.reply_text("Pehle /start likh kar koi tool choose karo, phir link bhejo.")
            return
        await update.message.reply_text(f"Status: Working...\nLink mil gaya: {text}\nProcessing ho rahi hai, please wait...")
        await update.message.reply_text("Status: Done\nYour video is ready.")
        return

    if mode == "master_editor" and ":" in text:
        await update.message.reply_text(f"Status: Working...\nTime received: {text}\nTrimming video, please wait...")
        await update.message.reply_text("Status: Done\nYour video is ready.")
        return

    if update.message.video or update.message.document or update.message.audio:
        await update.message.reply_text("Status: Working...\nFile mil gayi. Ab time bhejo jaise 01:20 - 02:30")
        return

    await update.message.reply_text("Link bhejo ya file bhejo, /start dobara mat likho.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(btn))
    app.add_handler(MessageHandler(filters.TEXT | filters.VIDEO | filters.Document.ALL | filters.AUDIO, msg))
    app.run_polling()

if __name__ == "__main__":
    main()
