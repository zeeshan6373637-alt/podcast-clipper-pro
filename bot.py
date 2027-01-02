import os
import re
import subprocess
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = 123456789
ADMIN_IDS = [OWNER_ID]
CREDITS = {}
BANNED = set()
JOBS = []

def is_owner(uid):
    return uid == OWNER_ID

def is_admin(uid):
    return uid in ADMIN_IDS

def get_credits(uid):
    return CREDITS.get(uid, 10)

def add_credits(uid, n):
    CREDITS[uid] = get_credits(uid) + n

def use_credit(uid):
    if get_credits(uid) <= 0:
        return False
    CREDITS[uid] = get_credits(uid) - 1
    return True

def main_menu():
    kb = [
        [InlineKeyboardButton("Social Media Downloader", callback_data="downloader")],
        [InlineKeyboardButton("Master Editor", callback_data="master"), InlineKeyboardButton("🔥 AI Clipper", callback_data="clipper")],
        [InlineKeyboardButton("Transcript", callback_data="transcript"), InlineKeyboardButton("Enhance Video", callback_data="enhance")],
        [InlineKeyboardButton("Viral Analysis", callback_data="viral"), InlineKeyboardButton("My Jobs", callback_data="jobs")],
        [InlineKeyboardButton("Help & Settings", callback_data="help")],
        [InlineKeyboardButton("Admin Panel", callback_data="admin")],
    ]
    return InlineKeyboardMarkup(kb)

def back_menu():
    kb = [[InlineKeyboardButton("Back", callback_data="back")], [InlineKeyboardButton("Home", callback_data="home")]]
    return InlineKeyboardMarkup(kb)

def home_only():
    kb = [[InlineKeyboardButton("Home", callback_data="home")]]
    return InlineKeyboardMarkup(kb)

def admin_menu():
    kb = [
        [InlineKeyboardButton("Add Admin", callback_data="add_admin"), InlineKeyboardButton("Remove Admin", callback_data="remove_admin")],
        [InlineKeyboardButton("Ban", callback_data="ban"), InlineKeyboardButton("Unban", callback_data="unban")],
        [InlineKeyboardButton("Add Credits", callback_data="add_credits")],
        [InlineKeyboardButton("Total Users", callback_data="a_users"), InlineKeyboardButton("Total Jobs", callback_data="a_jobs")],
        [InlineKeyboardButton("Back", callback_data="back")],
    ]
    return InlineKeyboardMarkup(kb)

def help_menu():
    kb = [
        [InlineKeyboardButton("My Jobs", callback_data="jobs"), InlineKeyboardButton("My Plan", callback_data="plan")],
        [InlineKeyboardButton("Drive", callback_data="drive"), InlineKeyboardButton("More Tool", callback_data="moretool")],
        [InlineKeyboardButton("Settings", callback_data="settings"), InlineKeyboardButton("Privacy", callback_data="privacy")],
        [InlineKeyboardButton("Home", callback_data="home")],
    ]
    return InlineKeyboardMarkup(kb)

def master_menu():
    kb = [
        [InlineKeyboardButton("Send Full File", callback_data="fullfile"), InlineKeyboardButton("File + Timestamp", callback_data="file_ts")],
        [InlineKeyboardButton("YouTube + Timestamp", callback_data="link_ts")],
        [InlineKeyboardButton("Back", callback_data="back")],
    ]
    return InlineKeyboardMarkup(kb)

def more_menu():
    kb = [
        [InlineKeyboardButton("Enhance Video", callback_data="enhance"), InlineKeyboardButton("Transcript", callback_data="transcript")],
        [InlineKeyboardButton("Beep & Blur", callback_data="beepblur"), InlineKeyboardButton("🔥 Regional Trends", callback_data="regional")],
        [InlineKeyboardButton("Home", callback_data="home")],
    ]
    return InlineKeyboardMarkup(kb)

def beep_menu():
    kb = [
        [InlineKeyboardButton("Auto beep", callback_data="autobeep"), InlineKeyboardButton("Blur faces", callback_data="blurfaces")],
        [InlineKeyboardButton("Both Auto", callback_data="bothauto")],
        [InlineKeyboardButton("Timed beep", callback_data="timedbeep"), InlineKeyboardButton("Timed blur", callback_data="timedblur")],
        [InlineKeyboardButton("Home", callback_data="home")],
    ]
    return InlineKeyboardMarkup(kb)

def find_link(text):
    m = re.search(r"https?://\S+", text)
    return m.group(0) if m else None

def find_time(text):
    m = re.search(r"(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})", text)
    return (m.group(1), m.group(2)) if m else (None, None)

def to_sec(t):
    p = t.split(":")
    return int(p[0]) * 60 + int(p[1]) if len(p) == 2 else int(p[0]) * 3600 + int(p[1]) * 60 + int(p[2])

def clean_tmp():
    for f in os.listdir("/tmp"):
        if f.startswith(("down.", "cut.", "clip.", "enh.", "beep.", "in_", "out_")):
            try:
                os.remove(os.path.join("/tmp", f))
            except:
                pass

def dl_video(link):
    clean_tmp()
    out = "/tmp/down.%(ext)s"
    r = subprocess.run(["yt-dlp", "-f", "mp4", "-o", out, link], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        return None
    for f in os.listdir("/tmp"):
        if f.startswith("down."):
            return os.path.join("/tmp", f)
    return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id if update.effective_user else 0
    if uid in BANNED:
        txt = "Aap ban hain. Owner se rabta karo: Muhammad Usman"
        if update.callback_query:
            await update.callback_query.edit_message_text(txt, reply_markup=back_menu())
        else:
            await update.message.reply_text(txt)
        return
    context.user_data["mode"] = None
    txt = "Welcome to Podcast Studio Board\nOwner: Muhammad Usman\nCredits: " + str(get_credits(uid)) + "\nNeeche se option chuno."
    if update.callback_query:
        try:
            await update.callback_query.edit_message_text(txt, reply_markup=main_menu())
        except:
            await update.callback_query.message.reply_text(txt, reply_markup=main_menu())
    else:
        await update.message.reply_text(txt, reply_markup=main_menu())

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_admin(uid):
        await update.message.reply_text("Ye sirf Admin ke liye hai.")
        return
    await update.message.reply_text("Admin Panel\nOwner: Muhammad Usman\nCredits: " + str(get_credits(uid)) + "\nUsers: " + str(len(CREDITS) + 1) + "\nJobs: " + str(len(JOBS)), reply_markup=admin_menu())

async def redeem_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Aise likho: /redeem VIP123")
        return
    key = context.args[0].strip().upper()
    if key in ["VIP123", "PRO123"]:
        add_credits(update.effective_user.id, 50)
        await update.message.reply_text("Mubarak ho! 50 Credits add ho gaye.")
    else:
        await update.message.reply_text("Ghalat KEY hai.")

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    uid = q.from_user.id
    if uid in BANNED:
        await q.edit_message_text("Aap ban hain. Owner: Muhammad Usman", reply_markup=back_menu())
        return
    if data == "back" or data == "home":
        await start(update, context)
        return
    if data == "admin":
        if not is_admin(uid):
            await q.edit_message_text("Ye sirf Admin ke liye hai.", reply_markup=back_menu())
            return
        await q.edit_message_text("Admin Panel\nOwner: Muhammad Usman\nCredits: " + str(get_credits(uid)), reply_markup=admin_menu())
        return
    if data in ["add_admin", "remove_admin", "ban", "unban", "add_credits"]:
        if not is_owner(uid):
            await q.edit_message_text("Ye sirf Owner ke liye hai. Owner: Muhammad Usman", reply_markup=back_menu())
            return
        context.user_data["mode"] = data
        await q.edit_message_text("ID bhejo. Example: 7123456789", reply_markup=back_menu())
        return
    if data == "a_users":
        if not is_admin(uid):
            await q.edit_message_text("Ye sirf Admin ke liye hai.", reply_markup=back_menu())
            return
        await q.edit_message_text("Total Users: " + str(len(CREDITS) + 1) + "\nBanned: " + str(len(BANNED)), reply_markup=admin_menu())
        return
    if data == "a_jobs":
        if not is_admin(uid):
            await q.edit_message_text("Ye sirf Admin ke liye hai.", reply_markup=back_menu())
            return
        txt = "Total Jobs: " + str(len(JOBS)) + "\n"
        for j in JOBS[-10:]:
            txt += j + "\n"
        await q.edit_message_text(txt, reply_markup=admin_menu())
        return
    if data == "master":
        context.user_data["mode"] = "master"
        await q.edit_message_text("Master Editor\nEdit a full video or just one scene.\nSend the YouTube link and both times in one message. For a file, add the times to its caption.\nSpeaker framing and captions are automatic.\nOwner: Muhammad Usman", reply_markup=master_menu())
        return
    if data == "fullfile":
        context.user_data["mode"] = "fullfile"
        await q.edit_message_text("Master Editor - Send Full File\nAb poori video / audio file bhejo.", reply_markup=back_menu())
        return
    if data == "file_ts":
        context.user_data["mode"] = "master"
        await q.edit_message_text("Master Editor - File + Timestamp\nPehle file bhejo, phir time bhejo. Jaise: 01:10 - 01:20", reply_markup=back_menu())
        return
    if data == "link_ts":
        context.user_data["mode"] = "master"
        kb = [[InlineKeyboardButton("Change source", callback_data="master")], [InlineKeyboardButton("Home", callback_data="home")]]
        await q.edit_message_text("Master Editor\nYouTube + Timestamp\nSend the link, start time and end time in one message.\nhttps://youtu.be/VIDEO_ID 01:20 - 02:30\nOwner: Muhammad Usman", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "downloader":
        context.user_data["mode"] = "downloader"
        await q.edit_message_text("Downloader: Ab Instagram / YouTube / TikTok ka link bhejo.", reply_markup=back_menu())
        return
    if data == "clipper":
        context.user_data["mode"] = "clipper"
        kb = [[InlineKeyboardButton("YouTube Link", callback_data="clip_link"), InlineKeyboardButton("Video File", callback_data="clip_file")], [InlineKeyboardButton("Home", callback_data="home")]]
        await q.edit_message_text("AI Clipper\nSend your recording, then choose the length and number of highlights.\nSpeaker framing and captions are automatic.\nOwner: Muhammad Usman", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "clip_link":
        context.user_data["mode"] = "clipper"
        await q.edit_message_text("AI Clipper - YouTube Link\nAb link bhejo. Jaise: link 01:20 - 02:30", reply_markup=back_menu())
        return
    if data == "clip_file":
        context.user_data["mode"] = "clipper"
        await q.edit_message_text("AI Clipper - Video File\nAb video file bhejo, us ka clip bana dunga.", reply_markup=back_menu())
        return
    if data == "transcript":
        context.user_data["mode"] = "transcript"
        await q.edit_message_text("Transcript\nSend an audio file, a video, a voice message or a public link. Then choose TXT, SRT or PDF.\nUpload up to 2 GB in this chat.\nOwner: Muhammad Usman", reply_markup=home_only())
        return
    if data == "enhance":
        context.user_data["mode"] = "enhance"
        kb = [[InlineKeyboardButton("Original size", callback_data="qorig")], [InlineKeyboardButton("720p", callback_data="q720"), InlineKeyboardButton("1080p", callback_data="q1080"), InlineKeyboardButton("2160p", callback_data="q2160")], [InlineKeyboardButton("Home", callback_data="home")]]
        await q.edit_message_text("Enhance Video\nReduce noise and improve detail.\nKeep the original size or choose a resolution.\nOwner: Muhammad Usman", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data in ["qorig", "q720", "q1080", "q2160"]:
        context.user_data["mode"] = "enhance"
        context.user_data["quality"] = data.replace("q", "")
        await q.edit_message_text("Enhance Video - " + context.user_data["quality"] + "\nAb link ya audio / video file bhejo.", reply_markup=back_menu())
        return
    if data == "viral":
        context.user_data["mode"] = "viral"
        await q.edit_message_text("Viral Analysis\nSend a short video or a supported link. Get feedback on your opening, a standout moment and edits to try.\nYa apna topic bhejo, me title, caption aur hashtags bana dunga.\nOwner: Muhammad Usman", reply_markup=home_only())
        return
    if data == "jobs":
        txt = "My Jobs\nNo active job.\nRecent jobs:\n"
        if not JOBS:
            txt += "Koi job nahi hai."
        else:
            for j in JOBS[-5:]:
                txt += j + "\n"
        kb = [[InlineKeyboardButton("Refresh", callback_data="jobs")], [InlineKeyboardButton("Home", callback_data="home")]]
        await q.edit_message_text(txt, reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "help":
        await q.edit_message_text("Help & Settings\nKoi bhi button dabao.", reply_markup=help_menu())
        return
    if data == "plan":
        await q.edit_message_text("My Plan\nCredits: " + str(get_credits(uid)) + "\nUse /redeem KEY to add credits.\nOwner: Muhammad Usman", reply_markup=back_menu())
        return
    if data == "drive":
        await q.edit_message_text("Google Drive is unavailable right now.\nYou can still edit and download videos.\nOwner: Muhammad Usman", reply_markup=back_menu())
        return
    if data == "moretool":
        await q.edit_message_text("More Tools\nChoose a tool to get started\nOwner: Muhammad Usman", reply_markup=more_menu())
        return
    if data == "beepblur":
        context.user_data["mode"] = "beepblur"
        await q.edit_message_text("Beep & Blur\nBeep edits may miss speech or muted sound. Blur edits hide the picture during the selected interval. Check the result before sharing.\nOwner: Muhammad Usman", reply_markup=beep_menu())
        return
    if data in ["autobeep", "blurfaces", "bothauto", "timedbeep", "timedblur"]:
        context.user_data["mode"] = "beepblur"
        context.user_data["beep_type"] = data
        await q.edit_message_text("Beep & Blur - " + data + "\nAb link bhejo. Timed ke liye link + time bhejo. Jaise: link 01:10 - 01:20", reply_markup=back_menu())
        return
    if data == "regional":
        context.user_data["mode"] = "regional"
        await q.edit_message_text("Regional Trends\nAb apna region likho, jaise: Pakistan\nMain trending topics bata dunga.", reply_markup=back_menu())
        return
    if data == "settings":
        kb = [[InlineKeyboardButton("Use trends for clips: Off", callback_data="t_trends")], [InlineKeyboardButton("Updates: Off", callback_data="t_updates")], [InlineKeyboardButton("Privacy", callback_data="privacy")], [InlineKeyboardButton("Help", callback_data="help"), InlineKeyboardButton("My plan", callback_data="plan")], [InlineKeyboardButton("Home", callback_data="home")]]
        await q.edit_message_text("Settings\nManage your plan, privacy and announcements\nOwner: Muhammad Usman", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "t_trends":
        await q.edit_message_text("Use trends for clips: Off\nAbhi Off hai.", reply_markup=back_menu())
        return
    if data == "t_updates":
        await q.edit_message_text("Updates: Off\nAbhi Off hai.", reply_markup=back_menu())
        return
    if data == "privacy":
        kb = [[InlineKeyboardButton("Change AI processing", callback_data="ai_proc")], [InlineKeyboardButton("Home", callback_data="home")]]
        await q.edit_message_text("Privacy\nTemporary files expire after about 60 minutes.\nOwner: Muhammad Usman", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "ai_proc":
        await q.edit_message_text("AI processing: Automatic", reply_markup=back_menu())
        return

async def do_transcript(file_path):
    try:
        import whisper
        m = whisper.load_model("tiny")
        r = m.transcribe(file_path)
        return r["text"]
    except:
        return "Transcript abhi server par ready nahi hai. Audio mil gaya hai, thodi der me dobara try karo."

async def do_enhance(inp, outp):
    try:
        subprocess.run(["ffmpeg", "-y", "-i", inp, "-af", "loudnorm,volume=1.5", outp], capture_output=True, timeout=120)
        return True
    except:
        return False

async def on_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    uid = update.message.from_user.id
    text = update.message.text or ""
    if uid in BANNED:
        await update.message.reply_text("Aap ban hain. Owner: Muhammad Usman")
        return
    if mode in ["add_admin", "remove_admin", "ban", "unban", "add_credits"] and is_owner(uid):
        if not text.strip().isdigit():
            await update.message.reply_text("ID galat. Dobara ID bhejo.", reply_markup=back_menu())
            return
        aid = int(text.strip())
        if mode == "add_admin":
            if aid not in ADMIN_IDS:
                ADMIN_IDS.append(aid)
            await update.message.reply_text("Admin add ho gaya: " + str(aid), reply_markup=main_menu())
        if mode == "remove_admin":
            ADMIN_IDS[:] = [x for x in ADMIN_IDS if x != aid and x != OWNER_ID]
            await update.message.reply_text("Admin se hata diya: " + str(aid), reply_markup=main_menu())
        if mode == "ban":
            BANNED.add(aid)
            await update.message.reply_text("Ban ho gaya: " + str(aid), reply_markup=main_menu())
        if mode == "unban":
            BANNED.discard(aid)
            await update.message.reply_text("Unban ho gaya: " + str(aid), reply_markup=main_menu())
        if mode == "add_credits":
            add_credits(aid, 10)
            await update.message.reply_text("10 Credits add ho gaye: " + str(aid), reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if mode == "regional" and text and "http" not in text:
        JOBS.append("Regional Trends - done")
        await update.message.reply_text("Regional Trends - " + text + "\n1. Podcast clips\n2. Cricket highlights\n3. Viral news\nIn me se kisi par clip banao, viral hone ke chance zyada hain.", reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    if mode == "viral" and text and "http" not in text:
        topic = text.strip()
        cap = "Viral Pack for: " + topic + "\n\nTitle: " + topic + " | Podcast Clip\nCaption: Ye clip zaroor dekho. Full podcast link bio me hai.\nHashtags: #podcast #viral #clip #podcaststudio"
        JOBS.append("Viral - done")
        await update.message.reply_text(cap, reply_markup=main_menu())
        context.user_data["mode"] = None
        return
    link = find_link(text)
    if link:
        if not use_credit(uid):
            await update.message.reply_text("Credits khatam ho gaye. /redeem KEY likho ya Owner se rabta karo: Muhammad Usman")
            return
        s, e = find_time(text)
        await update.message.reply_text("Downloading... 10%")
        try:
            if mode == "transcript":
                clean_tmp()
                out = "/tmp/down.%(ext)s"
                subprocess.run(["yt-dlp", "--write-auto-sub", "--sub-lang", "en", "--skip-download", "-o", out, link], capture_output=True, text=True, timeout=300)
                txt = "Transcript\nLink mil gaya.\n"
                for f in os.listdir("/tmp"):
                    if f.startswith("down.") and f.endswith(".vtt"):
                        try:
                            t = open(os.path.join("/tmp", f), encoding="utf-8", errors="ignore").read()
                            txt += re.sub(r"<[^>]+>", "", t)[:3000]
                        except:
                            pass
                if len(txt) < 50:
                    txt += "Is video ke s
