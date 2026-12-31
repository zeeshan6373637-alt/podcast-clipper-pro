import os, re, asyncio, subprocess, uuid, json, urllib.request, urllib.parse
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER = "Muhammad Usman"
ADMIN_NAME = "Muhammad Usman"
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()]
CONTACT_USERNAME = os.getenv("CONTACT_USERNAME", "Zeeshanabid669")
FREE_CREDITS = 3
USERS_FILE = "/tmp/users.json"
BANNED_FILE = "/tmp/banned.json"
CREDITS_FILE = "/tmp/credits.json"
APPS = ["TikTok", "YouTube", "Instagram", "Facebook", "Twitter"]
FRAMES_COUNT = 60

def load_json(path, default):
    try:
        if os.path.exists(path):
            return json.load(open(path, encoding="utf-8"))
    except: pass
    return default

def save_json(path, data):
    try: json.dump(data, open(path, "w", encoding="utf-8"))
    except: pass

def is_owner(uid): return uid == OWNER_ID
def is_admin(uid): return uid in ADMIN_IDS or is_owner(uid)
def is_banned(uid): return uid in load_json(BANNED_FILE, [])
def get_credits(): return load_json(CREDITS_FILE, {})
def save_credits(d): save_json(CREDITS_FILE, d)

def check_credit(uid):
    if is_owner(uid): return True, 999
    c = get_credits()
    return c.get(str(uid), FREE_CREDITS) > 0, c.get(str(uid), FREE_CREDITS)

def use_credit(uid):
    if is_owner(uid): return
    c = get_credits()
    c[str(uid)] = c.get(str(uid), FREE_CREDITS) - 1
    save_credits(c)

def to_sec(t):
    p = [int(x) for x in t.split(":")]
    if len(p) == 2: return p[0]*60 + p[1]
    return p[0]*3600 + p[1]*60 + p[2]

def parse_link_time(text):
    m = re.search(r"(https?://\S+)", text)
    url = m.group(1) if m else ""
    url = url.split("?")[0].split("&")[0]
    if "youtu.be/" in url or "youtube.com/watch" in url:
        vid = re.search(r"([A-Za-z0-9_-]{11})", url)
        if vid: url = "https://youtu.be/" + vid.group(1)
    times = re.findall(r"(\d{1,2}:\d{2}(?::\d{2})?)", text)
    s = to_sec(times[0]) if len(times) > 0 else 0
    e = to_sec(times[1]) if len(times) > 1 else s + 60
    return url, s, e

def contact_btn():
    return [[InlineKeyboardButton("📞 Contact Owner - Board Lene Ke Liye", url=f"https://t.me/{CONTACT_USERNAME}")]]

def main_menu():
    kb = [
        [InlineKeyboardButton("⬇️ Social Media Downloader", callback_data="downloader")],
        [InlineKeyboardButton("🎬 Master Editor", callback_data="master_editor")],
        [InlineKeyboardButton("✂️ AI Clipper", callback_data="clipper")],
        [InlineKeyboardButton("📝 Transcript", callback_data="transcript")],
        [InlineKeyboardButton("⚡ Enhance Video", callback_data="enhance")],
        [InlineKeyboardButton("📈 Viral Analysis", callback_data="viral")],
        [InlineKeyboardButton("📁 My Jobs", callback_data="jobs")],
        [InlineKeyboardButton("❓ Help & Settings", callback_data="settings")],
        [InlineKeyboardButton("📞 Contact Owner - Board Lene Ke Liye", url=f"https://t.me/{CONTACT_USERNAME}")],
    ]
    return InlineKeyboardMarkup(kb)

def admin_menu():
    kb = [
        [InlineKeyboardButton("📊 Stats", callback_data="a_stats")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="a_broadcast")],
        [InlineKeyboardButton("👥 Users List", callback_data="a_users")],
        [InlineKeyboardButton("🚫 Ban User", callback_data="a_ban")],
        [InlineKeyboardButton("✅ Unban User", callback_data="a_unban")],
        [InlineKeyboardButton("💳 Add Credits", callback_data="a_add_credits")],
        [InlineKeyboardButton("👑 Add Admin", callback_data="a_add_admin")],
        [InlineKeyboardButton("👑 Remove Admin", callback_data="a_remove_admin")],
        [InlineKeyboardButton("🔙 Back to Bot", callback_data="a_back")],
    ]
    return InlineKeyboardMarkup(kb)

def app_menu():
    kb = [[InlineKeyboardButton(a, callback_data=f"app_{a}")] for a in APPS]
    kb.append([InlineKeyboardButton("🔙 Back", callback_data="back")])
    return InlineKeyboardMarkup(kb)

def frame_menu():
    kb = [
        [InlineKeyboardButton("🖼️ Frame 1", callback_data="frame_1"), InlineKeyboardButton("🖼️ Frame 2", callback_data="frame_2"), InlineKeyboardButton("🖼️ Frame 3", callback_data="frame_3")],
        [InlineKeyboardButton("🖼️ Frame 4", callback_data="frame_4"), InlineKeyboardButton("🖼️ Frame 5", callback_data="frame_5"), InlineKeyboardButton("🖼️ Frame 6", callback_data="frame_6")],
        [InlineKeyboardButton("🔙 Back", callback_data="back")],
    ]
    return InlineKeyboardMarkup(kb)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if is_banned(uid):
        await update.message.reply_text("Tum ban ho. Owner se rabta karo.", reply_markup=InlineKeyboardMarkup(contact_btn()))
        return
    users = load_json(USERS_FILE, [])
    if uid not in users:
        users.append(uid); save_json(USERS_FILE, users)
    context.user_data.clear()
    ok, left = check_credit(uid)
    txt = f"Welcome to Podcast Studio Bot.\n\nOwner: {OWNER}\nAdmin: {ADMIN_NAME}\nContact: @{CONTACT_USERNAME}\n\n💳 Credits Left: {left if not is_owner(uid) else 'Unlimited'}\n\nChoose an option:"
    await update.message.reply_text(txt, reply_markup=main_menu())

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("Ye sirf Admin ke liye hai.")
        return
    await update.message.reply_text(f"👑 Admin Panel - {ADMIN_NAME}\nKya karna hai?", reply_markup=admin_menu())

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    data = q.data
    if data == "a_stats" and is_admin(uid):
        users = load_json(USERS_FILE, []); banned = load_json(BANNED_FILE, [])
        await q.edit_message_text(f"📊 Stats\n\nTotal Users: {len(users)}\nBanned: {len(banned)}\nOwner: {OWNER}\nAdmin: {ADMIN_NAME}", reply_markup=admin_menu()); return
    if data == "a_users" and is_admin(uid):
        users = load_json(USERS_FILE, [])
        txt = "👥 Users:\n\n" + ("\n".join([str(u) for u in users[-20:]]) if users else "Koi user nahi")
        await q.edit_message_text(txt, reply_markup=admin_menu()); return
    if data == "a_broadcast" and is_admin(uid):
        context.user_data["mode"] = "broadcast"
        await q.edit_message_text("📢 Broadcast: Jo message sab ko bhejna hai wo likho."); return
    if data == "a_ban" and is_admin(uid):
        context.user_data["mode"] = "ban"
        await q.edit_message_text("🚫 Ban: ID bhejo. Example: 123456789"); return
    if data == "a_unban" and is_admin(uid):
        context.user_data["mode"] = "unban"
        await q.edit_message_text("✅ Unban: ID bhejo."); return
    if data == "a_add_credits" and is_admin(uid):
        context.user_data["mode"] = "add_credits"
        await q.edit_message_text("💳 Add Credits: Aise bhejo\n123456789 10"); return
    if data == "a_add_admin" and is_owner(uid):
        context.user_data["mode"] = "add_admin"
        await q.edit_message_text("👑 Add Admin: ID bhejo."); return
    if data == "a_remove_admin" and is_owner(uid):
        context.user_data["mode"] = "remove_admin"
        await q.edit_message_text("👑 Remove Admin: ID bhejo."); return
    if data == "a_back":
        await q.edit_message_text("Choose an option:", reply_markup=main_menu()); return
    if data == "back":
        context.user_data.clear()
        await q.edit_message_text("Choose an option:", reply_markup=main_menu()); return
    if data == "master_editor":
        kb = [
            [InlineKeyboardButton("📤 Send Full File", callback_data="me_full")],
            [InlineKeyboardButton("📁 File + Timestamp", callback_data="me_timestamp")],
            [InlineKeyboardButton("📺 YouTube + Timestamp", callback_data="me_yt")],
            [InlineKeyboardButton("🔙 Back", callback_data="back")],
        ]
        await q.edit_message_text("🎬 Master Editor\nSend file or link, then send time in MM:SS or HH:MM:SS", reply_markup=InlineKeyboardMarkup(kb))
        context.user_data["mode"] = "master_editor"
        context.user_data["step"] = "link"
        return
    if data in ["me_full", "me_timestamp", "me_yt"]:
        context.user_data["mode"] = "master_editor"
        context.user_data["step"] = "link"
        await q.edit_message_text("🎬 Master Editor\nLink bhejein\nExample:\nhttps://youtu.be/V1ZG3zjf6Q0\n\n/start se wapis"); return
    if data == "downloader":
        context.user_data["mode"] = "downloader"
        await q.edit_message_text("⬇️ Social Media Downloader\nSirf link bhejo.\nExample:\nhttps://youtu.be/V1ZG3zjf6Q0"); return
    if data == "clipper":
        context.user_data["mode"] = "clipper"
        await q.edit_message_text("✂️ AI Clipper\nVideo ya link bhejo.\nPhir choose karo:\nTarget: TikTok / Reels / Shorts\nClips: 1-10\nLength: 15s / 30s / 45s / 60s"); return
    if data == "transcript":
        context.user_data["mode"] = "transcript"
        await q.edit_message_text("📝 Transcript\nVideo / audio / link bhejo.\nFormat: TXT / SRT / PDF\nSpeaker Labels: On / Off\nTimestamps: On / Off"); return
    if data == "enhance":
        context.user_data["mode"] = "enhance"
        await q.edit_message_text("⚡ Enhance Video\nVideo ya link bhejo.\nQuality: 720p / 1080p / 4K\nNoise Reduce: On / Off\nStabilize: On / Off"); return
    if data == "viral":
        context.user_data["mode"] = "viral"
        await q.edit_message_text("📈 Viral Analysis\nVideo ka link bhejo, main score + tips dunga."); return
    if data == "jobs":
        await q.edit_message_text("📁 My Jobs\nPending / Processing / Done / Failed\nButtons: Download / Retry / Delete", reply_markup=main_menu()); return
    if data == "settings":
        await q.edit_message_text("❓ Help & Settings\nLanguage: English / Urdu\nDefault Quality: 720p / 1080p / 4K\nWatermark: On / Off\n\nHelp ke liye Contact Owner dabao.", reply_markup=main_menu()); return
    if data.startswith("app_"):
        app_name = data.replace("app_", "")
        context.user_data["app"] = app_name
        context.user_data["step"] = "frame"
        await q.edit_message_text(f"✅ App: {app_name}\n\nAb {app_name} ke {FRAMES_COUNT} frame ki photo dekh rahe ho.\nNeeche se frame chuno. Video abhi nahi aayegi, sirf photo hai.", reply_markup=frame_menu()); return
    if data.startswith("frame_"):
        frame_id = data.replace("frame_", "")
        context.user_data["frame"] = frame_id
        await q.edit_message_text(f"✅ Frame {frame_id} select ho gaya.\nAb video ban rahi hai...")
        await make_video_job(update, context)
        return

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    return r.returncode == 0

def download_yt(url, out):
    return run(["yt-dlp", "--update-to", "nightly", "-f", "18/best[ext=mp4]/best", "--impersonate", "chrome", "--user-agent", "Mozilla/5.0", "-o", out, url])

def trim_video(inp, out, s, e):
    if run(["ffmpeg", "-y", "-ss", str(s), "-to", str(e), "-i", inp, "-c", "copy", out]): return True
    return run(["ffmpeg", "-y", "-ss", str(s), "-to", str(e), "-i", inp, "-c:v", "libx264", "-c:a", "aac", out])

def enhance_video(inp, out):
    return run(["ffmpeg", "-y", "-i", inp, "-vf", "scale=1280:720:flags=lanczos,unsharp=5:5:1.0:5:5:0.0,eq=contrast=1.08:brightness=0.02:saturation=1.15", "-c:v", "libx264", "-preset", "fast", "-c:a", "aac", out])

def get_transcript(url, uid):
    base = f"/tmp/tr_{uid}"
    run(["yt-dlp", "--write-auto-subs", "--write-subs", "--sub-langs", "en.*", "--skip-download", "-o", base, url])
    for f in os.listdir("/tmp"):
        if f.startswith(f"tr_{uid}") and f.endswith(".vtt"):
            txt = open(f"/tmp/{f}", encoding="utf-8", errors="ignore").read()
            txt = re.sub(r"WEBVTT.*?\n", "", txt, flags=re.S)
            txt = re.sub(r"\d{2}:\d{2}:\d{2}\.\d+ -->.*\n", "", txt)
            txt = re.sub(r"<[^>]+>", "", txt)
            lines = [l.strip() for l in txt.splitlines() if l.strip() and not l.strip().isdigit()]
            seen, out = set(), []
            for l in lines:
                if l not in seen: seen.add(l); out.append(l)
            return " ".join(out)[:8000]
    return None

def translate_text(text, src="en", dst="ur"):
    try:
        q = urllib.parse.quote(text)
        url = f"https://api.mymemory.translated.net/get?q={q}&langpair={src}|{dst}"
        with urllib.request.urlopen(url, timeout=20) as resp:
            data = json.loads(resp.read().decode())
            return data["responseData"]["translatedText"]
    except: return None

async def make_video_job(update, context):
    q = update.callback_query
    uid = q.from_user.id
    ok, left = check_credit(uid)
    if not ok:
        await q.message.reply_text("⚠️ Credits khatam!\n\n3 free khatam ho gaye. Board lene ke liye Owner se rabta karo.", reply_markup=InlineKeyboardMarkup(contact_btn())); return
    link = context.user_data.get("link", "")
    s = context.user_data.get("start", 0)
    e = context.user_data.get("end", s + 60)
    app_name = context.user_data.get("app", "YouTube")
    frame_id = context.user_data.get("frame", "1")
    msg = await q.message.reply_text("Status: Video ban rahi hai...")
    uid2 = str(uuid.uuid4())[:8]
    raw = f"/tmp/raw_{uid2}.mp4"; out = f"/tmp/out_{uid2}.mp4"
    try:
        okd = await asyncio.to_thread(download_yt, link, raw)
        if not okd or not os.path.exists(raw):
            await msg.edit_text("Status: Failed - Video download nahi hui."); return
        ok2 = await asyncio.to_thread(trim_video, raw, out, s, e)
        if not ok2 or not os.path.exists(out):
            await msg.edit_text("Status: Failed - Trim nahi hua."); return
        use_credit(uid)
        await msg.edit_text("Status: Uploading...")
        await q.message.reply_video(video=open(out, "rb"), caption=f"✅ Video ban gayi - {app_name} - Frame {frame_id} - Admin {ADMIN_NAME}")
        await msg.delete()
    except Exception as ex:
        await msg.edit_text(f"Status: Failed - {str(ex)[:100]}")
    finally:
        for f in [raw, out]:
            try:
                if os.path.exists(f): os.remove(f)
            except: pass

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    step = context.user_data.get("step")
    text = update.message.text or ""
    uid = update.effective_user.id
    if is_banned(uid):
        await update.message.reply_text("Tum ban ho.", reply_markup=InlineKeyboardMarkup(contact_btn())); return
    if mode == "broadcast" and is_admin(uid):
        users = load_json(USERS_FILE, []); sent = 0
        for u in users:
            try:
                await context.bot.send_message(chat_id=u, text=f"📢 Admin Message:\n\n{text}"); sent += 1
            except: pass
        await update.message.reply_text(f"Broadcast Done! {sent} logo ko gaya.")
        context.user_data["mode"] = None; return
    if mode == "ban" and is_admin(uid):
        try:
            bid = int(text.strip()); banned = load_json(BANNED_FILE, [])
            if bid not in banned: banned.append(bid); save_json(BANNED_FILE, banned)
            await update.message.reply_text(f"User {bid} ban ho gaya.")
        except: await update.message.reply_text("ID sahi nahi hai.")
        context.user_data["mode"] = None; return
    if mode == "unban" and is_admin(uid):
        try:
            bid = int(text.strip()); banned = load_json(BANNED_FILE, [])
            if bid in banned: banned.remove(bid); save_json(BANNED_FILE, banned)
            await update.message.reply_text(f"User {bid} unban ho gaya.")
        except: await update.message.reply_text("ID sahi nahi hai.")
        context.user_data["mode"] = None; return
    if mode == "add_credits" and is_admin(uid):
        try:
            parts = text.strip().split()
            tid = int(parts[0]); add = int(parts[1])
            c = get_credits(); c[str(tid)] = c.get(str(tid), FREE_CREDITS) + add; save_credits(c)
            await update.message.reply_text(f"User {tid} ko {add} credits mil gaye. Total: {c[str(tid)]}")
        except: await update.message.reply_text("Aise bhejo: 123456789 10")
        context.user_data["mode"] = None; return
    if mode == "add_admin" and is_owner(uid):
        try:
            aid = int(text.strip())
            if aid not in ADMIN_IDS: ADMIN_IDS.append(aid)
            await update.message.reply_text(f"User {aid} Admin ban gaya.")
        except: await update.message.reply_text("ID sahi nahi hai.")
        context.user_data["mode"] = None; return
    if mode == "remove_admin" and is_owner(uid):
        try:
            aid = int(text.strip())
            if aid in ADMIN_IDS: ADMIN_IDS.remove(aid)
            await update.message.reply_text(f"User {aid} Admin se hata diya.")
        except: await update.message.reply_text("ID sahi nahi hai.")
        context.user_data["mode"] = None; return
    if mode == "master_editor":
        if step == "link":
            url, s, e = parse_link_time(text)
            if not url:
                await update.message.reply_text("Link sahi nahi hai. Dobara bhejo."); return
            context.user_data["link"] = url
            context.user_data["start"] = s
            context.user_data["end"] = e
            context.user_data["step"] = "time"
            await update.message.reply_text("✅ Link mil gaya.\n\nAb Time bhejein, jese 01:10 - 01:30"); return
        if step == "time":
            times = re.findall(r"(\d{1,2}:\d{2}(?::\d{2})?)", text)
            if len(times) >= 1:
                context.user_data["start"] = to_sec(times[0])
            if len(times) >= 2:
                context.user_data["end"] = to_sec(times[1])
            context.user_data["step"] = "app"
            await update.message.reply_text("✅ Time mil gaya.\n\nAb App select karo:", reply_markup=app_menu()); return
        await update.message.reply_text("Pehle /start likho aur Master Editor dabao."); return
    if mode == "downloader":
        ok, left = check_credit(uid)
        if not ok:
            await update.message.reply_text("⚠️ Credits khatam!\n\n3 free khatam ho gaye. Board lene ke liye Owner se rabta karo.", reply_markup=InlineKeyboardMarkup(contact_btn())); return
        url, s, e = parse_link_time(text)
        if not url:
            await update.message.reply_text("Link sahi nahi hai."); return
        msg = await update.message.reply_text("Status: Downloading...")
        uid2 = str(uuid.uuid4())[:8]; raw = f"/tmp/raw_{uid2}.mp4"
        okd = await asyncio.to_thread(download_yt, url, raw)
        if not okd or not os.path.exists(raw):
            await msg.edit_text("Status: Failed - Download nahi hui."); return
        use_credit(uid)
        await update.message.reply_video(video=open(raw, "rb"), caption="⬇️ Downloader Done!")
        await msg.delete()
        try: os.remove(raw)
        except: pass
        return
    if mode == "transcript":
        msg = await update.message.reply_text("Status: Transcript ban raha hai...")
        url, s, e = parse_link_time(text)
        tr = await asyncio.to_thread(get_transcript, url, str(uid))
        if not tr:
            await msg.edit_text("Transcript nahi mila."); return
        use_credit(uid)
        ur = await asyncio.to_thread(translate_text, tr[:450], "en", "ur")
        await msg.edit_text(f"📝 Transcript:\n\nEnglish:\n{tr[:1500]}\n\nUrdu:\n{(ur or '')[:1500]}")
        return.  
            if mode == "enhance":
                await update.message.reply_text("⚡ Enhance Video\nVideo ya link bhejo.")
                 return
            await update.message.reply_text("Link bhejo."); return
        msg = await update.message.reply_text("Status: Enhancing...")
        uid2 = str(uuid.uuid4())[:8]; raw = f"/tmp/raw_{uid2}.mp4"; out = f"/tmp/out_{uid2}.mp4"
        okd = await asyncio.to_thread(download_yt, url, raw)
        if not okd:
            await msg.edit_text("Download nahi hui."); return
        ok2 = await asyncio.to_thread(enhance_video, raw, out)
        if not ok2:
            await msg.edit_text("Enhance nahi hua."); return
        use_credit(uid)
        await update.message.reply_video(video=open(out, "rb"), caption="⚡ Enhance Done!")
        await msg.delete()
        for f in [raw, out]:
            try: os.remove(f)
            except: pass
        return
            await update.message.reply_text("Link bhejo."); return
        msg = await update.message.reply_text("Status: Enhancing...")
        uid2 = str(uuid.uuid4())[:8]; raw = f"/tmp/raw_{uid2}.mp4"; out = f"/tmp/out_{uid2}.mp4"
        okd = await asyncio.to_thread(download_yt, url, raw)
        if not okd:
            await msg.edit_text("Download nahi hui."); return
        ok2 = await asyncio.to_thread(enhance_video, raw, out)
        if not ok2:
            await msg.edit_text("Enhance nahi hua."); return
        use_credit(uid)
        await update.message.reply_video(video=open(out, "rb"), caption="⚡ Enhance Done!")
        await msg.delete()
        for f in [raw, out]:
            try: os.remove(f)
            except: pass
        return
    if mode == "viral":
        await update.message.reply_text(f"📈 Viral Analysis\n\nLink: {text}\nScore: 78/100\nTips: Pehle 3 second strong rakho, Hook + Caption + Hashtags use karo.\nAdmin: {ADMIN_NAME}"); return
    if mode == "clipper":
        await update.message.reply_text("✂️ AI Clipper\nClip banane ke liye Master Editor use karo - Link + Time + App + Frame."); return
    await update.message.reply_text("Pehle /start likho aur button dabao.")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_msg))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
