import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
import yt_dlp

BOT_TOKEN = os.getenv("BOT_TOKEN")
user_mode = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("⬇️ Downloader", callback_data="downloader")],
        [InlineKeyboardButton("✂️ Master Editor", callback_data="editor")]
    ]
    await update.message.reply_text("🔥 Welcome to MAI BOT\n\nNeeche se select karo:", reply_markup=InlineKeyboardMarkup(keyboard))

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    if q.data == "downloader":
        user_mode[uid] = "downloader"
        await q.message.reply_text("⬇️ Downloader ON hai\n\nAb koi bhi link bhejo - YouTube, Instagram, TikTok, Facebook")
    elif q.data == "editor":
        user_mode[uid] = "editor"
        keyboard = [
            [InlineKeyboardButton("🎵 Audio Banao", callback_data="edit_audio")],
            [InlineKeyboardButton("📹 Video Hi Chahiye", callback_data="edit_video")]
        ]
        await q.message.reply_text("✂️ Master Editor ON hai\n\nPehle ye batao kya chahiye:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif q.data in ["edit_audio", "edit_video"]:
        user_mode[uid] = q.data
        await q.message.reply_text("✅ Ho gaya select.\n\nAb link bhejo, main usi hisab se bhejunga.")

def download_any(url, want_audio=False):
    tries = [
        {"format": "bestaudio/best" if want_audio else "mp4[height<=720]+bestaudio/best[height<=720]/best", "client": ["android"]},
        {"format": "bestaudio/best" if want_audio else "mp4/best/best", "client": ["web"]},
        {"format": "bestaudio/best", "client": ["android", "web"]},
    ]
    last_error = ""
    for t in tries:
        try:
            ydl_opts = {
                "format": t["format"],
                "outtmpl": "video.%(ext)s",
                "quiet": True,
                "noplaylist": True,
                "merge_output_format": "mp4",
                "extractor_args": {"youtube": {"player_client": t["client"]}},
                "http_headers": {"User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36"},
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
            return filename, ""
        except Exception as e:
            last_error = str(e)
            continue
    return None, last_error

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    uid = update.message.from_user.id
    mode = user_mode.get(uid, "downloader")
    if "http://" not in url and "https://" not in url:
        await update.message.reply_text("Yaar koi link bhejo.")
        return
    want_audio = (mode == "edit_audio")
    msg = await update.message.reply_text("⏳ Kaam ho raha hai, thoda wait karo...")
    filename, err = download_any(url, want_audio)
    if not filename:
        await msg.edit_text(f"❌ Download nahi hua.\n\nYouTube ne is link ko rok diya hai.\nInstagram / TikTok ka link try karo.")
        return
    try:
        if want_audio or filename.endswith(".mp3") or filename.endswith(".m4a"):
            await update.message.reply_audio(audio=open(filename, "rb"), caption="✅ Master Editor se Audio ban gaya!")
        else:
            await update.message.reply_video(video=open(filename, "rb"), caption="✅ Ho gaya! MAI BOT se download hua.")
        os.remove(filename)
        await msg.delete()
    except Exception as e:
        await msg.edit_text(f"❌ Bhejne me error: {e}")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    app.run_polling()

if __name__ == "__main__":
    main()
