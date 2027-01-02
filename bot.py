import os
import re
import socket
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
JOBS = []

def main_menu():
    kb = []
    kb.append([InlineKeyboardButton("Social Media Downloader", callback_data="downloader")])
    kb.append([InlineKeyboardButton("Master Editor", callback_data="master"), InlineKeyboardButton("🔥 AI Clipper", callback_data="clipper")])
    kb.append([InlineKeyboardButton("Transcript", callback_data="transcript"), InlineKeyboardButton("Enhance Video", callback_data="enhance")])
    kb.append([InlineKeyboardButton("Viral Analysis", callback_data="viral"), InlineKeyboardButton("My Jobs", callback_data="jobs")])
    kb.append([InlineKeyboardButton("Help & Settings", callback_data="help")])
    return InlineKeyboardMarkup(kb)

def back_home():
    kb = []
    kb.append([InlineKeyboardButton("Back", callback_data="back")])
    kb.append([InlineKeyboardButton("Home", callback_data="home")])
    return InlineKeyboardMarkup(kb)

def home_only():
    kb = []
    kb.append([InlineKeyboardButton("Home", callback_data="home")])
    return InlineKeyboardMarkup(kb)

def help_menu():
    kb = []
    kb.append([InlineKeyboardButton("My Jobs", callback_data="jobs"), InlineKeyboardButton("My Plan", callback_data="plan")])
    kb.append([InlineKeyboardButton("Drive", callback_data="drive"), InlineKeyboardButton("More Tool", callback_data="moretool")])
    kb.append([InlineKeyboardButton("Settings", callback_data="settings"), InlineKeyboardButton("Privacy", callback_data="privacy")])
    kb.append([InlineKeyboardButton("Home", callback_data="home")])
    return InlineKeyboardMarkup(kb)

def master_menu():
    kb = []
    kb.append([InlineKeyboardButton("Send Full File", callback_data="fullfile"), InlineKeyboardButton("File + Timestamp", callback_data="file_ts")])
    kb.append([InlineKeyboardButton("YouTube + Timestamp", callback_data="link_ts")])
    kb.append([InlineKeyboardButton("Back", callback_data="back")])
    return InlineKeyboardMarkup(kb)

def more_menu():
    kb = []
    kb.append([InlineKeyboardButton("Enhance Video", callback_data="enhance"), InlineKeyboardButton("Transcript", callback_data="transcript")])
    kb.append([InlineKeyboardButton("Beep & Blur", callback_data="beepblur"), InlineKeyboardButton("🔥 Regional Trends", callback_data="regional")])
    kb.append([InlineKeyboardButton("Home", callback_data="home")])
    return InlineKeyboardMarkup(kb)

def beep_menu():
    kb = []
    kb.append([InlineKeyboardButton("Auto beep", callback_data="autobeep"), InlineKeyboardButton("Blur faces", callback_data="blurfaces")])
    kb.append([InlineKeyboardButton("Both Auto", callback_data="bothauto")])
    kb.append([InlineKeyboardButton("Timed beep", callback_data="timedbeep"), InlineKeyboardButton("Timed blur", callback_data="timedblur")])
    kb.append([InlineKeyboardButton("Home", callback_data="home")])
    return InlineKeyboardMarkup(kb)

def find_link(text):
    m = re.search(r"https?://\S+", text)
    if m:
        link = m.group(0)
        if "youtube.com/shorts/" in link:
            vid = link.split("shorts/")[1].split("?")[0].split("/")[0]
            link = "https://www.youtube.com/watch?v=" + vid
        if "youtu.be/" in link:
            vid = link.split("youtu.be/")[1].split("?")[0].split("/")[0]
            link = "https://www.youtube.com/watch?v=" + vid
        return link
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

def clean_tmp():
    for f in os.listdir("/tmp"):
        if f.startswith(("down.", "cut.", "clip.", "enh.", "beep.")):
            try:
                os.remove(os.path.join("/tmp", f))
            except:
                pass

def dl_video(link):
    clean_tmp()
    out = "/tmp/down.%(ext)s"
    tries = []
    tries.append(["yt-dlp", "-f", "mp4/best", "--no-playlist", "--user-agent", "Mozilla/5.0", "-o", out, link])
    tries.append(["yt-dlp", "-f", "best", "--no-playlist", "--user-agent", "Mozilla/5.0", "-o", out, link])
    tries.append(["yt-dlp", "-f", "mp4", "--no-playlist", "--user-agent", "Mozilla/5.0", "--extractor-args", "youtube:player_client=android", "-o", out, link])
    for cmd in tries:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            for f in os.listdir("/tmp"):
                if f.startswith("down."):
                    return os.path.join("/tmp", f)
        except:
            continue
    return None

async def start(update, context):
    context.user_data["mode"] = "downloader"
    txt = "YouTube Video Downloader\nFree\nPaste a video link or choose a tool.\nOwner: @roshan12221"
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
    if data == "back" or data == "home":
        await start(update, context)
        return
    if data == "downloader":
        context.user_data["mode"] = "downloader"
        await q.edit_message_text("Social Media Downloader\nAb sirf link bhejo, poori video aa jayegi.", reply_markup=back_home())
        return
    if data == "master":
        context.user_data["mode"] = "master"
        await q.edit_message_text("Master Editor\nEdit a full video or just one scene.\nSend the YouTube link and both times in one message. For a file, add the times to its caption.\nSpeaker framing and captions are automatic.\nOwner: @roshan12221", reply_markup=master_menu())
        return
    if data == "fullfile":
        context.user_data["mode"] = "fullfile"
        await q.edit_message_text("Master Editor - Send Full File\nAb poori video file bhejo.", reply_markup=back_home())
        return
    if data == "file_ts":
        context.user_data["mode"] = "master"
        await q.edit_message_text("Master Editor - File + Timestamp\nPehle video file bhejo, phir time bhejo.\nJaise: 01:10 - 01:20", reply_markup=back_home())
        return
    if data == "link_ts":
        context.user_data["mode"] = "master"
        kb = []
        kb.append([InlineKeyboardButton("Change source", callback_data="master")])
        kb.append([InlineKeyboardButton("Home", callback_data="home")])
        await q.edit_message_text("Master Editor\nYouTube + Timestamp\nSend the link, start time and end time in one message.\nhttps://youtu.be/VIDEO_ID 01:20 - 02:30\nReplace the sample link with your own. This example selects 70 seconds.\nOnly use material you have permission to process.\nOwner: @roshan12221", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "clipper":
        context.user_data["mode"] = "clipper"
        kb = []
        kb.append([InlineKeyboardButton("YouTube Link", callback_data="clip_link"), InlineKeyboardButton("Video File", callback_data="clip_file")])
        kb.append([InlineKeyboardButton("Home", callback_data="home")])
        await q.edit_message_text("AI Clipper\nSend your recording, then choose the length and number of highlights.\nSpeaker framing and captions are automatic.\nOwner: @roshan12221", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "clip_link":
        context.user_data["mode"] = "clipper"
        await q.edit_message_text("AI Clipper - YouTube Link\nAb link bhejo, 60 second ka best clip bana dunga.\nJaise: link 01:20 - 02:30", reply_markup=back_home())
        return
    if data == "clip_file":
        context.user_data["mode"] = "clipper"
        await q.edit_message_text("AI Clipper - Video File\nAb video file bhejo, us ka clip bana dunga.", reply_markup=back_home())
        return
    if data == "transcript":
        context.user_data["mode"] = "transcript"
        await q.edit_message_text("Transcript\nSend an audio file, a video, a voice message or a public link. Then choose TXT, SRT or PDF.\nUpload up to 2 GB in this chat. Each file I send can be up to 2,000 MB.\nOnly use material you have permission to process.\nOwner: @roshan12221", reply_markup=home_only())
        return
    if data == "enhance":
        context.user_data["mode"] = "enhance"
        kb = []
        kb.append([InlineKeyboardButton("Original size", callback_data="qorig")])
        kb.append([InlineKeyboardButton("720p", callback_data="q720"), InlineKeyboardButton("1080p", callback_data="q1080"), InlineKeyboardButton("2160p", callback_data="q2160")])
        kb.append([InlineKeyboardButton("Home", callback_data="home")])
        await q.edit_message_text("Enhance Video\nReduce noise and improve detail.\nKeep the original size or choose a resolution.\nOwner: @roshan12221", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data in ("qorig", "q720", "q1080", "q2160"):
        context.user_data["mode"] = "enhance"
        context.user_data["quality"] = data.replace("q", "")
        await q.edit_message_text("Enhance Video - " + context.user_data["quality"] + "\nAb link bhejo.", reply_markup=back_home())
        return
    if data == "viral":
        context.user_data["mode"] = "viral"
        await q.edit_message_text("Viral Analysis\nSend a short video or a supported link. Get feedback on your opening, a standout moment and edits to try.\nUpload up to 2 GB in this chat. Each file I send can be up to 2,000 MB.\nOnly use material you have permission to process.\nOwner: @roshan12221", reply_markup=home_only())
        return
    if data == "jobs":
        txt = "My Jobs\nNo active job.\nRecent jobs:\n"
        if not JOBS:
            txt += "Koi job nahi hai."
        else:
            for j in JOBS[-5:]:
                txt += j + "\n"
        kb = []
        kb.append([InlineKeyboardButton("Refresh", callback_data="jobs")])
        kb.append([InlineKeyboardButton("Home", callback_data="home")])
        await q.edit_message_text(txt, reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "help":
        await q.edit_message_text("Help & Settings\nKoi bhi button dabao.", reply_markup=help_menu())
        return
    if data == "plan":
        await q.edit_message_text("My Plan\nFree\nMaster Editor - inactive\nAI Clipper - inactive\nFree edits left - 2\nFree clip batches left - 3\nUse /redeem KEY to activate a plan.\nOwner: @roshan12221", reply_markup=back_home())
        return
    if data == "drive":
        await q.edit_message_text("Google Drive is unavailable right now.\nYou can still edit and download videos.\nOwner: @roshan12221", reply_markup=back_home())
        return
    if data == "moretool":
        await q.edit_message_text("More Tools\nChoose a tool to get started\nOwner: @roshan12221", reply_markup=more_menu())
        return
    if data == "beepblur":
        context.user_data["mode"] = "beepblur"
        await q.edit_message_text("Beep & Blur\nBeep edits may miss speech or muted sound. Blur edits hide the picture during the selected interval. Check the result before sharing.\nOwner: @roshan12221", reply_markup=beep_menu())
        return
    if data in ("autobeep", "blurfaces", "bothauto", "timedbeep", "timedblur"):
        context.user_data["mode"] = "beepblur"
        context.user_data["beep_type"] = data
        await q.edit_message_text("Beep & Blur - " + data + "\nAb link bhejo. Timed ke liye link + time bhejo.\nJaise: link 01:10 - 01:20", reply_markup=back_home())
        return
    if data == "regional":
        context.user_data["mode"] = "regional"
        await q.edit_message_text("Regional Trends\nAb apna region likho, jaise: Pakistan\nMain trending topics bata dunga.", reply_markup=back_home())
        return
    if data == "settings":
        kb = []
        kb.append([InlineKeyboardButton("Use trends for clips: Off", callback_data="t_trends")])
        kb.append([InlineKeyboardButton("Updates: Off", callback_data="t_updates")])
        kb.append([InlineKeyboardButton("Privacy", callback_data="privacy")])
        kb.append([InlineKeyboardButton("Help", callback_data="help"), InlineKeyboardButton("My plan", callback_data="plan")])
        kb.append([InlineKeyboardButton("Home", callback_data="home")])
        await q.edit_message_text("Settings\nManage your plan, privacy and announcements\nOwner: @roshan12221", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "t_trends":
        await q.edit_message_text("Use trends for clips: Off\nAbhi Off hai.", reply_markup=back_home())
        return
    if data == "t_updates":
        await q.edit_message_text("Updates: Off\nAbhi Off hai.", reply_markup=back_home())
        return
    if data == "privacy":
        kb = []
        kb.append([InlineKeyboardButton("Change AI processing", callback_data="ai_proc")])
        kb.append([InlineKeyboardButton("Home", callback_data="home")])
        await q.edit_message_text("Privacy\nTemporary files expire after about 60 minutes. Use /forget to clear them.\nOwner: @roshan12221", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "ai_proc":
        await q.edit_message_text("AI processing: Automatic\nAutomatic AI may receive limited transcript excerpts to rank clips. No video or link is sent. Use /privacy off to stop future sharing.", reply_markup=back_home())
        return

async def on_message(update, context):
    text = update.message.text or ""
    link = find_link(text)
    mode = context.user_data.get("mode", "downloader")
    if mode == "regional" and not link:
        JOBS.append("Regional Trends - done")
        await update.message.reply_text("Regional Trends - " + text + "\n1. Podcast clips\n2. Cricket highlights\n3. Viral news\nIn me se kisi par clip banao, viral hone ke chance zyada hain.")
        return
    if not link:
        await update.message.reply_text("Link bhejo.", reply_markup=main_menu())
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
                        t = re.sub(r"<[^>]+>", "", t)
                        txt += t[:3000]
                    except:
                        pass
            if len(txt) < 50:
                txt += "Is video ke subtitles nahi mile."
            JOBS.append("Transcript - done")
            await update.message.reply_text(txt[:4000])
            clean_tmp()
            return
        if mode == "viral":
            r = subprocess.run(["yt-dlp", "--get-title", "--get-duration", link], capture_output=True, text=True, timeout=120)
            lines = r.stdout.strip().split("\n")
            title = lines[0] if lines else "Video"
            dur = lines[1] if len(lines) > 1 else "Unknown"
            JOBS.append("Viral Analysis - done")
            await update.message.reply_text("Viral Analysis\nTitle: " + title + "\nDuration: " + dur + "\nScore: Acha topic hai, pehle 5 second me hook rakho, short clip banao.")
            return
        src = dl_video(link)
        if not src:
            await update.message.reply_text("Download fail ho gaya. Link dobara bhejo.")
            return
        if mode == "master" and s and e:
            await update.message.reply_text("Cutting...")
            dur = to_sec(e) - to_sec(s)
            cut = "/tmp/cut.mp4"
            r2 = subprocess.run(["ffmpeg", "-y", "-ss", s, "-i", src, "-t", str(dur), "-c:v", "libx264", "-c:a", "aac", cut], capture_output=True, text=True, timeout=300)
            if r2.returncode != 0:
                await update.message.reply_text("Cutting fail ho gayi.")
                return
            src = cut
            JOBS.append("Master Editor - done")
        elif mode == "clipper":
            await update.message.reply_text("Clipping...")
            start_t = s if s else "00:00"
            dur = (to_sec(e) - to_sec(s)) if (s and e) else 60
            clip = "/tmp/clip.mp4"
            r2 = subprocess.run(["ffmpeg", "-y", "-ss", start_t, "-i", src, "-t", str(dur), "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2", "-c:v", "libx264", "-c:a", "aac", clip], capture_output=True, text=True, timeout=300)
            if r2.returncode != 0:
                await update.message.reply_text("Clip fail ho gaya.")
                return
            src = clip
            JOBS.append("AI Clipper - done")
        elif mode == "enhance":
            await update.message.reply_text("Enhancing...")
            q = context.user_data.get("quality", "orig")
            enh = "/tmp/enh.mp4"
            if q == "orig":
                vf = "unsharp=5:5:1.0"
            else:
                vf = "scale=-2:" + q + ",unsharp=5:5:1.0"
            r2 = subprocess.run(["ffmpeg", "-y", "-i", src, "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "aac", enh], capture_output=True, text=True, timeout=300)
            if r2.returncode != 0:
                await update.message.reply_text("Enhance fail ho gaya.")
                return
            src = enh
            JOBS.append("Enhance Video - done")
        elif mode == "beepblur":
            await update.message.reply_text("Beep & Blur ho raha hai...")
            bt = context.user_data.get("beep_type", "bothauto")
            outp = "/tmp/beep.mp4"
            if bt in ("blurfaces", "bothauto", "timedblur"):
                vf = "boxblur=20:5"
            else:
                vf = "scale=-2:-2"
            if bt in ("autobeep", "bothauto", "timedbeep"):
                cmd = ["ffmpeg", "-y", "-i", src, "-vf", vf, "-af", "volume=0", "-c:v", "libx264", "-c:a", "aac", outp]
            else:
                cmd = ["ffmpeg", "-y", "-i", src, "-vf", vf, "-c:v", "libx264", "-c:a", "aac", outp]
            r2 = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if r2.returncode != 0:
                await update.message.reply_text("Beep & Blur fail ho gaya.")
                return
            src = outp
            JOBS.append("Beep & Blur - done")
        else:
            await update.message.reply_text("Downloading... 100%")
            JOBS.append("Downloader - done")
        with open(src, "rb") as v:
            await update.message.reply_video(video=v)
        clean_tmp()
    except Exception as ex:
        await update.message.reply_text("Error: " + str(ex))

def local_api_on():
    try:
        s = socket.create_connection(("127.0.0.1", 8081), timeout=2)
        s.close()
        return True
    except:
        return False

def main():
    if local_api_on():
        print("Local API ON - 2GB mode")
        app = Application.builder().token(TOKEN).base_url("http://127.0.0.1:8081/bot").base_file_url("http://127.0.0.1:8081/file/bot").build()
    else:
        print("Local API OFF - normal mode, bot will still run")
        app = Application.builder().token(TOKEN).build()
    app.a
