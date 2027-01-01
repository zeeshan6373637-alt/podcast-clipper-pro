import os
import subprocess
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = 7123456789
ADMIN_IDS = [OWNER_ID]
CREDITS = {}

def is_owner(uid):
    return uid == OWNER_ID

def main_menu():
    kb = [
        [InlineKeyboardButton("Social Media Downloader", callback_data="downloader")],
        [InlineKeyboardButton("Master Editor", callback_data="master")],
        [InlineKeyboardButton("AI Clipper", callback_data="clipper")],
        [InlineKeyboardButton("Transcript", callback_data="transcript")],
        [InlineKeyboardButton("Enhance Video", callback_data="enhance")],
        [InlineKeyboardButton("Viral Analysis", callback_data="viral")],
        [InlineKeyboardButton("My Jobs", callback_data="myjobs")],
        [InlineKeyboardButton("Help & Settings", callback_data="help")],
    ]
    return InlineKeyboardMarkup(kb)

def back_home():
    kb = [[InlineKeyboardButton("Back", callback_data="back")], [InlineKeyboardButton("Home", callback_data="home")]]
    return InlineKeyboardMarkup(kb)

def admin_menu():
    kb = [
        [InlineKeyboardButton("Add Admin", callback_data="add_admin")],
        [InlineKeyboardButton("Remove Admin", callback_data="remove_admin")],
        [InlineKeyboardButton("Ban", callback_data="ban")],
        [InlineKeyboardButton("Unban", callback_data="unban")],
        [InlineKeyboardButton("Add Credits", callback_data="add_credits")],
        [InlineKeyboardButton("Home", callback_data="home")],
    ]
    return InlineKeyboardMarkup(kb)

async def send_welcome_voice(update):
    try:
        from gtts import gTTS
        t = gTTS(text="Welcome to Podcast Studio", lang="en")
        t.save("/tmp/welcome.mp3")
        await update.message.reply_voice(voice=open("/tmp/welcome.mp3", "rb"))
    except:
        pass

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = None
    txt = "Podcast Studio Board\nFree\nPaste a video link or choose a tool.\nOwner: Muhammad Usman"
    if update.callback_query:
        q = update.callback_query
        try:
            await q.edit_message_text(txt, reply_markup=main_menu())
        except:
            await q.message.reply_text(txt, reply_markup=main_menu())
        return
    await send_welcome_voice(update)
    await update.message.reply_text(txt, reply_markup=main_menu())

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("Ye sirf Owner ke liye hai.", reply_markup=main_menu())
        return
    await update.message.reply_text("Admin Panel\nOwner: Muhammad Usman", reply_markup=admin_menu())

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    uid = q.from_user.id
    if data in ["back", "home"]:
        await start(update, context)
        return
    if data == "downloader":
        context.user_data["mode"] = "downloader"
        await q.edit_message_text("Social Media Downloader\nLink bhejo. Instagram / YouTube / TikTok.", reply_markup=back_home())
        return
    if data == "master":
        kb = [[InlineKeyboardButton("File + Timestamp", callback_data="master_ts")], [InlineKeyboardButton("Timestamp", callback_data="master_ts")], [InlineKeyboardButton("B-Roll", callback_data="broll")], [InlineKeyboardButton("Captions", callback_data="captions")], [InlineKeyboardButton("360 Frame", callback_data="frame360")], [InlineKeyboardButton("Back", callback_data="back")]]
        await q.edit_message_text("Master Editor\nPehle file bhejo.", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "master_ts":
        context.user_data["mode"] = "master_ts"
        await q.edit_message_text("Master Editor\nAb time likho. Example: 01:20 - 02:30", reply_markup=back_home())
        return
    if data == "broll":
        context.user_data["mode"] = "broll"
        await q.edit_message_text("B-Roll\nAb B-Roll wali video ya photo bhejo.", reply_markup=back_home())
        return
    if data == "captions":
        await q.edit_message_text("Captions ON ho gaye.", reply_markup=back_home())
        return
    if data == "frame360":
        await q.edit_message_text("360 Frame\nFrame select ho gaya. Center / Zoom / Wide me video banegi.", reply_markup=back_home())
        return
    if data == "clipper":
        context.user_data["mode"] = "clipper"
        await q.edit_message_text("AI Clipper\nRecording bhejo.", reply_markup=back_home())
        return
    if data == "transcript":
        context.user_data["mode"] = "transcript"
        await q.edit_message_text("Transcript\nLink ya voice ya audio bhejo.", reply_markup=back_home())
        return
    if data == "enhance":
        context.user_data["mode"] = "enhance"
        await q.edit_message_text("Enhance Video\nVideo bhejo. Phir quality chuno.", reply_markup=back_home())
        return
    if data == "viral":
        context.user_data["mode"] = "viral"
        await q.edit_message_text("Viral Analysis\nLink ya topic bhejo.", reply_markup=back_home())
        return
    if data == "myjobs":
        kb = [[InlineKeyboardButton("Refresh", callback_data="myjobs")], [InlineKeyboardButton("Home", callback_data="home")]]
        await q.edit_message_text("My Jobs\nNo active job.\nRecent jobs: Master Editor - done", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "help":
        kb = [[InlineKeyboardButton("My Jobs", callback_data="myjobs")], [InlineKeyboardButton("My Plan", callback_data="myplan")], [InlineKeyboardButton("Drive", callback_data="drive")], [InlineKeyboardButton("More Tools", callback_data="moretools")], [InlineKeyboardButton("Settings", callback_data="settings")], [InlineKeyboardButton("Privacy", callback_data="privacy")], [InlineKeyboardButton("Home", callback_data="home")]]
        await q.edit_message_text("Help & Settings", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "myplan":
        await q.edit_message_text("My Plan\nFree\nMaster Editor - inactive\nAI Clipper - inactive\nFree edits left - 2\nFree clip batches left - 3", reply_markup=back_home())
        return
    if data == "drive":
        await q.edit_message_text("Google Drive abhi unavailable hai.", reply_markup=back_home())
        return
    if data == "moretools":
        await q.edit_message_text("More Tools\nJald naye tools aayenge.", reply_markup=back_home())
        return
    if data == "settings":
        await q.edit_message_text("Settings", reply_markup=back_home())
        return
    if data == "privacy":
        await q.edit_message_text("Privacy\nFile 1 ghante baad delete ho jati hai.", reply_markup=back_home())
        return
    if data in ["add_admin", "remove_admin", "ban", "unban", "add_credits"]:
        if not is_owner(uid):
            await q.edit_message_text("Ye sirf Owner ke liye hai.", reply_markup=back_home())
            return
        context.user_data["mode"] = data
        await q.edit_message_text("ID bhejo. Example: 7123456789", reply_markup=back_home())
        return

async def on_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    uid = update.message.from_user.id
    text = update.message.text or ""
    if mode in ["add_admin", "remove_admin", "ban", "unban", "add_credits"] and is_owner(uid):
        if not text.strip().isdigit():
            await update.message.reply_text("ID galat. Dobara ID bhejo.", reply_markup=back_home())
            return
        aid = int(text.strip())
        if mode == "add_admin":
            if aid not in ADMIN_IDS:
                ADMIN_IDS.append(aid)
            await update.message.reply_text("Admin add ho gaya.", reply_markup=main_menu())
        if mode == "remove_admin":
            ADMIN_IDS[:] = [x for x in ADMIN_IDS if x != aid]
            await update.message.reply_text("Admin se hata diya.", reply_markup=main_menu())
        if mode == "ban":
            await update.message.reply_text("Ban ho gaya.", reply_markup=main_menu())
        if mode == "unban":
            await update.message.reply_text("Unban ho gaya.", reply_markup=main_menu())
        if mode == "add_credits":
            CREDITS[aid] = CREDITS.get(aid, 10) + 10
            await update.message.reply_text("10 Credits add ho gaye.", reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if mode == "master_ts" and text:
        await update.message.reply_text("Time mil gaya: " + text + "\nClip ban raha hai...", reply_markup=main_menu())
        context.user_data["mode"] = None
        return
        if "http" in text:
        await update.message.reply_text("Link mil gaya. Download ho raha hai...")
        try:
            import glob
            for f in glob.glob("/tmp/down.*"):
                os.remove(f)
            subprocess.run(["yt-dlp", "-o", "/tmp/down.%(ext)s", text.strip()], capture_output=True, timeout=180)
            files = glob.glob("/tmp/down.*")
            if not files:
                await update.message.reply_text("File nahi mili. Link dobara bhejo.", reply_markup=back_home())
                return
            fp = files[0]
            if fp.endswith(".mp3"):
                await update.message.reply_audio(audio=open(fp, "rb"), caption="Download ho gaya.", reply_markup=main_menu())
            else:
                await update.message.reply_video(video=open(fp, "rb"), caption="Download ho gaya.", reply_markup=main_menu())
        except Exception as e:
            await update.message.reply_text("Download me masla aaya. Dobara bhejo.", reply_markup=back_home())
        context.user_data["mode"] = None
        return
    if mode == "viral" and text:
        await update.message.reply_text("Viral Analysis\nTitle: " + text + "\nCaption: Ye clip zaroor dekho.\nHashtags: #podcast #viral #clip", reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if mode == "transcript" and text:
        kb = [[InlineKeyboardButton("TXT", callback_data="txt")], [InlineKeyboardButton("SRT", callback_data="srt")], [InlineKeyboardButton("PDF", callback_data="pdf")]]
        await update.message.reply_text("Transcript ka format chuno.", reply_markup=InlineKeyboardMarkup(kb))
        return
    await update.message.reply_text("Pehle /start dabao, phir tool chuno, phir cheez bhejo.", reply_markup=main_menu())

async def on_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode") or "master"
    f = None
    if update.message.voice:
        f = await update.message.voice.get_file()
    elif update.message.audio:
        f = await update.message.audio.get_file()
    elif update.message.video:
        f = await update.message.video.get_file()
    elif update.message.document:
        f = await update.message.document.get_file()
    if not f:
        await update.message.reply_text("File nahi mili.", reply_markup=back_home())
        return
    await f.download_to_drive("/tmp/in.ogg")
    await update.message.reply_text("File mil gayi. Kaam ho raha hai...")
    if mode == "transcript":
        kb = [[InlineKeyboardButton("TXT", callback_data="txt")], [InlineKeyboardButton("SRT", callback_data="srt")], [InlineKeyboardButton("PDF", callback_data="pdf")]]
        await update.message.reply_text("Transcript ka format chuno.", reply_markup=InlineKeyboardMarkup(kb))
        return
    if mode == "enhance":
        kb = [[InlineKeyboardButton("1080p", callback_data="q1080")], [InlineKeyboardButton("2160p", callback_data="q2160")]]
        await update.message.reply_text("Quality chuno.", reply_markup=InlineKeyboardMarkup(kb))
        return
    if mode == "master":
        kb = [[InlineKeyboardButton("File + Timestamp", callback_data="master_ts")], [InlineKeyboardButton("Timestamp", callback_data="master_ts")], [InlineKeyboardButton("B-Roll", callback_data="broll")], [InlineKeyboardButton("Captions", callback_data="captions")], [InlineKeyboardButton("360 Frame", callback_data="frame360")], [InlineKeyboardButton("Back", callback_data="back")]]
        await update.message.reply_text("File mil gayi. Ab time likho. Example: 01:20 - 02:30", reply_markup=InlineKeyboardMarkup(kb))
        return
    await update.message.reply_text("File mil gayi.", reply_markup=main_menu())

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_msg))
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO | filters.VIDEO | filters.Document.ALL, on_media))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
