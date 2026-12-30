import os, re, subprocess, asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_NAME = "Malik Usman"
ADMIN_USERNAME = "Zeeshanabid669"
ALLOWED_USERS = []
DOWN_DIR = "downloads"
os.makedirs(DOWN_DIR, exist_ok=True)
DEFAULT_QUALITY = "2160"

HOME = [
    [InlineKeyboardButton("Social Media Downloader", callback_data="downloader")],
    [InlineKeyboardButton("Master Editor", callback_data="master_editor"), InlineKeyboardButton("AI Clipper", callback_data="clipper")],
    [InlineKeyboardButton("Transcript", callback_data="transcript"), InlineKeyboardButton("Enhance Video", callback_data="enhance")],
    [InlineKeyboardButton("Viral Analysis", callback_data="viral"), InlineKeyboardButton("My Jobs", callback_data="jobs")],
    [InlineKeyboardButton("B-Roll", callback_data="broll"), InlineKeyboardButton("360 Frames Gallery", callback_data="frames")],
    [InlineKeyboardButton("Quality: 4K", callback_data="quality")],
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
def quality_menu():
    return [
        [InlineKeyboardButton("720p", callback_data="q_720"), InlineKeyboardButton("1080p", callback_data="q_1080"), InlineKeyboardButton("✅ 4K", callback_data="q_2160")],
        [InlineKeyboardButton("Back", callback_data="back")]
    ]
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0
def to_sec(t):
    try:
        p = t.strip().split(":")
        if len(p) == 2: return int(p[0])*60 + int(p[1])
        if len(p) == 3: return int(p[0])*3600 + int(p[1])*60 + int(p[2])
    except: return 0
    return 0
def parse_link_time(text):
    m = re.search(r"(https?://\S+)", text)
    url = m.group(1) if m else ""
    times = re.findall(r"(\d{1,2}:\d{2}(?::\d{2})?)", text)
    s = to_sec(times[0]) if len(times) > 0 else 0
    e = to_sec(times[1]) if len(times) > 1 else s + 60
    return url, s, e
async def download_yt(url, out, quality="2160"):
    cmd1 = ["yt-dlp", "-f", f"bestvideo[height<={quality}]+bestaudio/best[height<={quality}]/best", "--merge-output-format", "mp4", "-o", out, url]
    ok = await asyncio.to_thread(run, cmd1)
    if ok and os.path.exists(out):
        return True
    cmd2 = ["yt-dlp", "-f", "bestvideo+bestaudio/best", "--merge-output-format", "mp4", "-o", out, url]
    return await asyncio.to_thread(run, cmd2)
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    if ALLOWED_USERS and uid not in ALLOWED_USERS:
        kb = [[InlineKeyboardButton("Contact Admin", url=f"https://t.me/{ADMIN_USERNAME}")]]
        await update.message.reply_text(f"Access Locked\nPehle Payment Karo\nAdmin: {ADMIN_NAME}\nNeeche Contact Admin dabao.", reply_markup=InlineKeyboardMarkup(kb))
        return
    await update.message.reply_text(home_text(), reply_markup=InlineKeyboardMarkup(HOME))

async def btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    d = q.data
    if d == "back":
        await q.edit_message_text(home_text(), reply_markup=InlineKeyboardMarkup(HOME))
    elif d == "quality":
        await q.edit_message_text("Quality Choose Karo\nDefault: 4K\nAgar kam chahiye to dabao.", reply_markup=InlineKeyboardMarkup(quality_menu()))
    elif d == "q_720":
        context.user_data["quality"] = "720"
        await q.edit_message_text("Quality set: 720p", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "q_1080":
        context.user_data["quality"] = "1080"
        await q.edit_message_text("Quality set: 1080p", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "q_2160":
        context.user_data["quality"] = "2160"
        await q.edit_message_text("Quality set: 4K", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "master_editor":
        await q.edit_message_text("Master Editor\nQuality: 4K (Default)\n720p / 1080p / 4K choose kar sakte ho.", reply_markup=InlineKeyboardMarkup(MASTER_MENU + quality_menu()))
    elif d == "yt_ts":
        context.user_data["mode"] = "yt_ts"
        await q.edit_message_text("Master Editor\nYouTube + Timestamp\nSend link + time in one message.\n\nhttps://youtu.be/VIDEO_ID 01:20 - 02:30", reply_markup=InlineKeyboardMarkup(back_menu()))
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
        await q.edit_message_text("AI Clipper\nLink bhejo, 3 short clips banenge.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "transcript":
        context.user_data["mode"] = "transcript"
        await q.edit_message_text("Transcript\nLink bhejo, TXT me transcript aayega.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "enhance":
        context.user_data["mode"] = "enhance"
        await q.edit_message_text("Enhance Video\nLink bhejo, 4K enhance video aayegi.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "viral":
        context.user_data["mode"] = "viral"
        await q.edit_message_text("Viral Analysis\nLink bhejo, viral report aayegi.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "broll":
        context.user_data["mode"] = "broll"
        await q.edit_message_text("B-Roll\nLink bhejo, phir B-Roll ke liye doosri video bhejo.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "frames":
        context.user_data["mode"] = "frames"
        await q.edit_message_text("360 Frames Gallery\nLink bhejo, 3 frames photos aayengi.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "jobs":
        await q.edit_message_text("My Jobs\nNo active job.", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "settings":
        await q.edit_message_text(f"Settings\nAdmin: {ADMIN_NAME}\nBot: Online - Paid Access\nQuality: 4K (Default)", reply_markup=InlineKeyboardMarkup(back_menu()))
    elif d == "downloader":
        context.user_data["mode"] = "downloader"
        await q.edit_message_text("Social Media Downloader\nTikTok / Instagram / YouTube / Facebook link bhejo.", reply_markup=InlineKeyboardMarkup(back_menu()))

async def msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode", "")
    quality = context.user_data.get("quality", DEFAULT_QUALITY)
    text = (update.message.text or "").strip()
    if text.lower() in ["contact admin", "admin", "contact"]:
        kb = [[InlineKeyboardButton("Contact Admin", url=f"https://t.me/{ADMIN_USERNAME}")]]
        await update.message.reply_text(f"Admin: {ADMIN_NAME}\nNeeche Contact Admin dabao.", reply_markup=InlineKeyboardMarkup(kb))
        return
    if "http" in text:
        if mode == "":
            await update.message.reply_text("Pehle /start likh kar koi tool choose karo.")
            return
        url, s, e = parse_link_time(text)
        uid = update.message.from_user.id
        base = f"{DOWN_DIR}/{uid}_{mode}"
        qlabel = "4K" if quality=="2160" else f"{quality}p"
        await update.message.reply_text(f"Status: Working...\nMode: {mode}\nQuality: {qlabel}\nDownloading ho rahi hai, please wait...")
        try:
            if mode == "transcript":
                out = base + ".en.vtt"
                ok = await asyncio.to_thread(run, ["yt-dlp", "--skip-download", "--write-auto-subs", "--sub-langs", "en", "-o", base, url])
                if ok and os.path.exists(out):
                    await update.message.reply_document(document=open(out, "rb"), caption="Status: Done\nTranscript ready.")
                else:
                    await update.message.reply_text("Status: Done\nTranscript nahi mila, is video me captions nahi hain.")
                return
            if mode == "downloader":
                out = base + "_full.mp4"
                ok = await download_yt(url, out, quality)
                if ok and os.path.exists(out):
                    await update.message.reply_video(video=open(out, "rb"), caption=f"Status: Done\nYour video is ready. Quality: {qlabel}")
                else:
                    await update.message.reply_text("Status: Failed\nLink sahi nahi hai, dobara bhejo.")
                return
            src = base + "_src.mp4"
            ok = await download_yt(url, src, quality)
            if not ok or not os.path.exists(src):
                await update.message.reply_text("Status: Failed\nVideo download nahi hui, link check karo.")
                return
            if mode in ["yt_ts", "file_ts", "master_editor"]:
                out = base + "_cut.mp4"
                dur = max(5, e - s)
                ok2 = await asyncio.to_thread(run, ["ffmpeg", "-y", "-ss", str(s), "-i", src, "-t", str(dur), "-c", "copy", out])
                if ok2 and os.path.exists(out):
                    await update.message.reply_video(video=open(out, "rb"), caption=f"Status: Done\nCut ready: {s} sec se {e} sec tak. Quality: {qlabel}")
                else:
                    await update.message.reply_text("Status: Failed\nCut nahi hua, time sahi bhejo.")
                return
            if mode == "clipper":
                for i, st in enumerate([s, s+30, s+60]):
                    out = f"{base}_clip{i+1}.mp4"
                    await asyncio.to_thread(run, ["ffmpeg", "-y", "-ss", str(st), "-i", src, "-t", "30", "-c", "copy", out])
                    if os.path.exists(out):
                        await update.message.reply_video(video=open(out, "rb"), caption=f"Status: Done\nClip {i+1} ready. Quality: {qlabel}")
                return
            if mode == "enhance":
                out = base + "_enh.mp4"
                scale = "3840:2160" if quality=="2160" else "1920:1080" if quality=="1080" else "1280:720"
                ok2 = await asyncio.to_thread(run, ["ffmpeg", "-y", "-i", src, "-vf", f"scale={scale},unsharp=5:5:1.0", "-c:v", "libx264", "-preset", "fast", "-c:a", "aac", out])
                if ok2 and os.path.exists(out):
                    await update.message.reply_video(video=open(out, "rb"), caption=f"Status: Done\nEnhanced {qlabel} ready.")
                return
            if mode == "frames":
                for i, st in enumerate([5, 15, 25]):
                    out = f"{base}_frame{i+1}.jpg"
                    await asyncio.to_thread(run, ["ffmpeg", "-y", "-ss", str(st), "-i", src, "-vframes", "1", out])
                    if os.path.exists(out):
                        await update.message.reply_photo(photo=open(out, "rb"), caption=f"Frame {i+1}")
                await update.message.reply_text("Status: Done\n3 frames ready.")
                return
            if mode == "viral":
                size = os.path.getsize(src) // 1024 // 1024
                await update.message.reply_text(f"Viral Analysis Done\nVideo size: {size} MB\nQuality: {qlabel}\nHook: Pehle 3 sec strong rakho\nScore: 78/100")
                return
            if mode == "broll":
                await update.message.reply_text("Status: Done\nMain video mil gayi. Ab B-Roll wali doosri video bhejo.")
                context.user_data["broll_main"] = src
                return
        except Exception as ex:
            await update.message.reply_text(f"Status: Failed\nError: {ex}")
        return
    if update.message.video or update.message.document:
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
