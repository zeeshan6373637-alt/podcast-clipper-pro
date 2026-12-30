import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
import yt_dlp

BOT_TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("⬇️ Downloader", callback_data="downloader")]]
    await update.message.reply_text("🔥 Welcome to MAI BOT\n\nNeeche se Downloader select karo:", reply_markup=InlineKeyboardMarkup(keyboard))

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "downloader":
        await q.message.reply_text("⬇️ Downloader ON hai\n\nAb koi bhi link bhejo - YouTube, Instagram, TikTok, Facebook, Twitter\nMain download karke bhejunga.")

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if "http://" not in url and "https://" not in url:
        await update.message.reply_text("Yaar koi link bhejo, jaise YouTube / Instagram / TikTok ka link.")
        return
    msg = await update.message.reply_text("⏳ Download ho raha hai, thoda wait karo...")
    filename = None
    # 1st try - Android client, 2nd try - Web client, 3rd try - Audio only
    tries = [
        {"format": "mp4[height<=720]+bestaudio/best[height<=720]/best", "client": ["android"]},
        {"format": "mp4/best/best", "client": ["web"]},
        {"format": "bestaudio/best", "client": ["android", "web"]},
    ]
    success = False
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
            success = True
            break
        except Exception as e:
            last_error = str(e)
            continue
    if not success:
        await msg.edit_text(f"❌ Download nahi hua.\n\nWajah: YouTube ne is link ko rok diya hai.\n\nKoi dusra link try karo, jaise Instagram / TikTok ka.")
        return
    try:
        if filename and os.path.exists(filename):
            if filename.endswith(".mp3") or filename.endswith(".m4a") or filename.endswith(".webm"):
                await update.message.reply_audio(audio=open(filename, "rb"), caption="✅ Ho gaya! Audio download hua - MAI BOT")
            else:
                await update.message.reply_video(video=open(filename, "rb"), caption="✅ Ho gaya! MAI BOT se download hua.")
            os.remove(filename)
        else:
            for f in os.listdir("."):
                if f.startswith("video."):
                    await update.message.reply_video(video=open(f, "rb"), caption="✅ Ho gaya! MAI BOT se download hua.")
                    os.remove(f)
                    break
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
