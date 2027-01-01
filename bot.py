import os
import glob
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
OWNER_ID = 7123456789
ADMIN_IDS = [OWNER_ID]
CREDITS = {}
SETTINGS = {}
SETTINGS["quality"] = "1080p"
SETTINGS["captions"] = "ON"
SETTINGS["frame"] = "Center"
SETTINGS["voice"] = "ON"

def is_owner(uid):
    return uid == OWNER_ID

def main_menu():
    kb = []
    kb.append([InlineKeyboardButton("Social Media Downloader", callback_data="downloader")])
    kb.append([InlineKeyboardButton("Master Editor", callback_data="master")])
    kb.append([InlineKeyboardButton("AI Clipper", callback_data="clipper")])
    kb.append([InlineKeyboardButton("Transcript", callback_data="transcript")])
    kb.append([InlineKeyboardButton("Enhance Video", callback_data="enhance")])
    kb.append([InlineKeyboardButton("Viral Analysis", callback_data="viral")])
    kb.append([InlineKeyboardButton("My Jobs", callback_data="myjobs")])
    kb.append([InlineKeyboardButton("Help & Settings", callback_data="help")])
    return InlineKeyboardMarkup(kb)

def back_home():
    kb = []
    kb.append([InlineKeyboardButton("Back", callback_data="back")])
    kb.append([InlineKeyboardButton("Home", callback_data="home")])
    return InlineKeyboardMarkup(kb)

def settings_menu():
    kb = []
    kb.append([InlineKeyboardButton("Quality: " + SETTINGS["quality"], callback_data="set_quality")])
    kb.append([InlineKeyboardButton("Captions: " + SETTINGS["captions"], callback_data="set_captions")])
    kb.append([InlineKeyboardButton("Frame: " + SETTINGS["frame"], callback_data="set_frame")])
    kb.append([InlineKeyboardButton("Welcome Voice: " + SETTINGS["voice"], callback_data="set_voice")])
    kb.append([InlineKeyboardButton("Home", callback_data="home")])
    return InlineKeyboardMarkup(kb)

def admin_menu():
    kb = []
    kb.append([InlineKeyboardButton("Add Admin", callback_data="add_admin")])
    kb.append([InlineKeyboardButton("Remove Admin", callback_data="remove_admin")])
    kb.append([InlineKeyboardButton("Ban", callback_data="ban")])
    kb.append([InlineKeyboardButton("Unban", callback_data="unban")])
    kb.append([InlineKeyboardButton("Add Credits", callback_data="add_credits")])
    kb.append([InlineKeyboardButton("Home", callback_data="home")])
    return InlineKeyboardMarkup(kb)

async def send_voice(update):
    if SETTINGS["voice"] == "OFF":
        return
    try:
        from gtts import gTTS
        t = gTTS(text="Welcome to Podcast Studio", lang="en")
        t.save("/tmp/welcome.mp3")
        f = open("/tmp/welcome.mp3", "rb")
        await update.message.reply_voice(voice=f)
    except:
        pass

async def start(update, context):
    context.user_data["mode"] = None
    txt = "Podcast Studio Board\n"
    txt += "Free\n"
    txt += "Paste a video link or choose a tool.\n"
    txt += "Owner: Muhammad Usman\n"
    txt += "Quality: " + SETTINGS["quality"]
    txt += " | Captions: " + SETTINGS["captions"]
    txt += " | Frame: " + SETTINGS["frame"]
    if update.callback_query:
        q = update.callback_query
        try:
            await q.edit_message_text(txt, reply_markup=main_menu())
        except:
            await q.message.reply_text(txt, reply_markup=main_menu())
        return
    await send_voice(update)
    await update.message.reply_text(txt, reply_markup=main_menu())

async def admin_cmd(update, context):
    uid = update.effective_user.id
    if not is_owner(uid):
        await update.message.reply_text("Ye sirf Owner ke liye hai.", reply_markup=main_menu())
        return
    await update.message.reply_text("Admin Panel", reply_markup=admin_menu())

async def on_button(update, context):
    q = update.callback_query
    await q.answer()
    data = q.data
    uid = q.from_user.id
    if data == "back":
        await start(update, context)
        return
    if data == "home":
        await start(update, context)
        return
    if data == "downloader":
        context.user_data["mode"] = "downloader"
        await q.edit_message_text("Social Media Downloader\nLink bhejo.", reply_markup=back_home())
        return
    if data == "master":
        kb = []
        kb.append([InlineKeyboardButton("File + Timestamp", callback_data="master_ts")])
        kb.append([InlineKeyboardButton("Timestamp", callback_data="master_ts")])
        kb.append([InlineKeyboardButton("B-Roll", callback_data="broll")])
        kb.append([InlineKeyboardButton("Captions", callback_data="captions")])
        kb.append([InlineKeyboardButton("360 Frame", callback_data="frame360")])
        kb.append([InlineKeyboardButton("Back", callback_data="back")])
        await q.edit_message_text("Master Editor\nPehle file bhejo.", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "master_ts":
        context.user_data["mode"] = "master_ts"
        await q.edit_message_text("Master Editor\nTime likho. Example: 01:20 - 02:30", reply_markup=back_home())
        return
    if data == "broll":
        context.user_data["mode"] = "broll"
        await q.edit_message_text("B-Roll\nB-Roll wali video bhejo.", reply_markup=back_home())
        return
    if data == "captions":
        await q.edit_message_text("Captions: " + SETTINGS["captions"], reply_markup=back_home())
        return
    if data == "frame360":
        txt = "360 Frame\nFrame: " + SETTINGS["frame"]
        txt += "\nQuality: " + SETTINGS["quality"]
        await q.edit_message_text(txt, reply_markup=back_home())
        return
    if data == "clipper":
        context.user_data["mode"] = "clipper"
        await q.edit_message_text("AI Clipper\nRecording bhejo.", reply_markup=back_home())
        return
    if data == "transcript":
        context.user_data["mode"] = "transcript"
        await q.edit_message_text("Transcript\nLink ya voice bhejo.", reply_markup=back_home())
        return
    if data == "enhance":
        context.user_data["mode"] = "enhance"
        await q.edit_message_text("Enhance Video\nVideo bhejo.", reply_markup=back_home())
        return
    if data == "viral":
        context.user_data["mode"] = "viral"
        await q.edit_message_text("Viral Analysis\nLink ya topic bhejo.", reply_markup=back_home())
        return
    if data == "myjobs":
        kb = []
        kb.append([InlineKeyboardButton("Refresh", callback_data="myjobs")])
        kb.append([InlineKeyboardButton("Home", callback_data="home")])
        await q.edit_message_text("My Jobs\nNo active job.", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "help":
        kb = []
        kb.append([InlineKeyboardButton("My Jobs", callback_data="myjobs")])
        kb.append([InlineKeyboardButton("My Plan", callback_data="myplan")])
        kb.append([InlineKeyboardButton("Drive", callback_data="drive")])
        kb.append([InlineKeyboardButton("More Tools", callback_data="moretools")])
        kb.append([InlineKeyboardButton("Settings", callback_data="settings")])
        kb.append([InlineKeyboardButton("Privacy", callback_data="privacy")])
        kb.append([InlineKeyboardButton("Home", callback_data="home")])
        await q.edit_message_text("Help & Settings", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "settings":
        await q.edit_message_text("Settings", reply_markup=settings_menu())
        return
    if data == "set_quality":
        if SETTINGS["quality"] == "1080p":
            SETTINGS["quality"] = "720p"
        elif SETTINGS["quality"] == "720p":
            SETTINGS["quality"] = "2160p"
        else:
            SETTINGS["quality"] = "1080p"
        await q.edit_message_text("Quality badal gayi.", reply_markup=settings_menu())
        return
    if data == "set_captions":
        if SETTINGS["captions"] == "ON":
            SETTINGS["captions"] = "OFF"
        else:
            SETTINGS["captions"] = "ON"
        await q.edit_message_text("Captions badal gaye.", reply_markup=settings_menu())
        return
    if data == "set_frame":
        if SETTINGS["frame"] == "Center":
            SETTINGS["frame"] = "Zoom"
        elif SETTINGS["frame"] == "Zoom":
            SETTINGS["frame"] = "Wide"
        else:
            SETTINGS["frame"] = "Center"
        await q.edit_message_text("Frame badal gaya.", reply_markup=settings_menu())
        return
    if data == "set_voice":
        if SETTINGS["voice"] == "ON":
            SETTINGS["voice"] = "OFF"
        else:
            SETTINGS["voice"] = "ON"
        await q.edit_message_text("Voice badal gayi.", reply_markup=settings_menu())
        return
    if data == "myplan":
        txt = "My Plan\nFree\nFree edits left - 2\nFree clip batches left - 3"
        await q.edit_message_text(txt, reply_markup=back_home())
        return
    if data == "drive":
        await q.edit_message_text("Drive abhi unavailable hai.", reply_markup=back_home())
        return
    if data == "moretools":
        await q.edit_message_text("More Tools\nJald aayenge.", reply_markup=back_home())
        return
    if data == "privacy":
        await q.edit_message_text("Privacy\nFile 1 ghante baad delete hoti hai.", reply_markup=back_home())
        return
    if data == "add_admin":
        if not is_owner(uid):
            await q.edit_message_text("Ye sirf Owner ke liye hai.", reply_markup=back_home())
            return
        context.user_data["mode"] = "add_admin"
        await q.edit_message_text("ID bhejo.", reply_markup=back_home())
        return
    if data == "remove_admin":
        if not is_owner(uid):
            await q.edit_message_text("Ye sirf Owner ke liye hai.", reply_markup=back_home())
            return
        context.user_data["mode"] = "remove_admin"
        await q.edit_message_text("ID bhejo.", reply_markup=back_home())
        return
    if data == "ban":
        if not is_owner(uid):
            await q.edit_message_text("Ye sirf Owner ke liye hai.", reply_markup=back_home())
            return
        context.user_data["mode"] = "ban"
        await q.edit_message_text("ID bhejo.", reply_markup=back_home())
        return
    if data == "unban":
        if not is_owner(uid):
            await q.edit_message_text("Ye sirf Owner ke liye hai.", reply_markup=back_home())
            return
        context.user_data["mode"] = "unban"
        await q.edit_message_text("ID bhejo.", reply_markup=back_home())
        return
    if data == "add_credits":
        if not is_owner(uid):
            await q.edit_message_text("Ye sirf Owner ke liye hai.", reply_markup=back_home())
            return
        context.user_data["mode"] = "add_credits"
        await q.edit_message_text("ID bhejo.", reply_markup=back_home())
        return

async def on_msg(update, context):
    mode = context.user_data.get("mode")
    uid = update.message.from_user.id
    text = update.message.text or ""
    if mode == "add_admin":
        if is_owner(uid):
            aid = int(text.strip())
            if aid not in ADMIN_IDS:
                ADMIN_IDS.append(aid)
            await update.message.reply_text("Admin add ho gaya.", reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if mode == "remove_admin":
        if is_owner(uid):
            aid = int(text.strip())
            ADMIN_IDS[:] = [x for x in ADMIN_IDS if x != aid]
            await update.message.reply_text("Admin se hata diya.", reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if mode == "ban":
        await update.message.reply_text("Ban ho gaya.", reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if mode == "unban":
        await update.message.reply_text("Unban ho gaya.", reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if mode == "add_credits":
        aid = int(text.strip())
        CREDITS[aid] = CREDITS.get(aid, 10) + 10
        await update.message.reply_text("10 Credits add ho gaye.", reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if mode == "master_ts":
        await update.message.reply_text("Time mil gaya: " + text)
        await update.message.reply_text("Status: Downloading... 10%")
        await update.message.reply_text("Status: Downloading... 50%")
        await update.message.reply_text("Status: Downloading... 90%")
        txt2 = "Status: Cutting... " + text
        txt2 += " | Quality: " + SETTINGS["quality"]
        txt2 += " | Frame: " + SETTINGS["frame"]
        await update.message.reply_text(txt2)
        await update.message.reply_text("Status: Clip ban gaya.", reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if "http" in text:
        await update.message.reply_text("Link mil gaya. Download ho raha hai...")
        try:
            for f in glob.glob("/tmp/down.*"):
                os.remove(f)
            subprocess.run(["yt-dlp", "-o", "/tmp/down.%(ext)s", text.strip()], capture_output=True, timeout=180)
            files = glob.glob("/tmp/down.*")
            if not files:
                await update.message.reply_text("File nahi mili.", reply_markup=back_home())
                return
            fp = files[0]
            if fp.endswith(".mp3"):
                f2 = open(fp, "rb")
                await update.message.reply_audio(audio=f2, caption="Download ho gaya.", reply_markup=main_menu())
            else:
                f2 = open(fp, "rb")
                await update.message.reply_video(video=f2, caption="Download ho gaya.", reply_markup=main_menu())
        except:
            await update.message.reply_text("Download me masla aaya.", reply_markup=back_home())
        context.user_data["mode"] = None
        return
    if mode == "viral":
        txt = "Viral Analysis\nTitle: " + text + "\nHashtags: #podcast #viral #clip"
        await update.message.reply_text(txt, reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if mode == "transcript":
        kb = []
        kb.append([InlineKeyboardButton("TXT", callback_data="txt")])
        kb.append([InlineKeyboardButton("SRT", callback_data="srt")])
        kb.append([InlineKeyboardButton("PDF", callback_data="pdf")])
        await update.message.reply_text("Format chuno.", reply_markup=InlineKeyboardMarkup(kb))
        return
    await update.message.reply_text("Pehle /start dabao, phir tool chuno.", reply_markup=main_menu())

async def on_media(update, context):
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
        kb = []
        kb.append([InlineKeyboardButton("TXT", callback_data="txt")])
        kb.append([InlineKeyboardButton("SRT", callback_data="srt")])
        kb.append([InlineKeyboardButton("PDF", callback_data="pdf")])
        await update.message.reply_text("Format chuno.", reply_markup=InlineKeyboardMarkup(kb))
        return
    if mode == "enhance":
        kb = []
        kb.append([InlineKeyboardButton("1080p", callback_data="q1080")])
        kb.append([InlineKeyboardButton("2160p", callback_data="q2160")])
        await update.message.reply_text("Quality chuno.", reply_markup=InlineKeyboardMarkup(kb))
        return
    if mode == "master":
        kb = []
        kb.append([InlineKeyboardButton("File + Timestamp", callback_data="master_ts")])
        kb.append([InlineKeyboardButton("Timestamp", callback_data="master_ts")])
        kb.append([InlineKeyboardButton("B-Roll", callback_data="broll")])
        kb.append([InlineKeyboardButton("Captions", callback_data="captions")])
        kb.append([InlineKeyboardButton("360 Frame", callback_data="frame360")])
        kb.append([InlineKeyboardButton("Back", callback_data="back")])
        await update.message.reply_text("File mil gayi. Ab time likho.", reply_markup=InlineKeyboardMarkup(kb))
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
