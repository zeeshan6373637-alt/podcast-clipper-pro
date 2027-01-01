import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = 7123456789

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

async def send_welcome_voice(update):
    try:
        from gtts import gTTS
        t = gTTS(text="Welcome to Podcast Studio", lang="en")
        t.save("/tmp/welcome.mp3")
        await update.message.reply_voice(voice=open("/tmp/welcome.mp3", "rb"))
    except:
        pass

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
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

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    if data in ["back", "home"]:
        await start(update, context)
        return
    if data == "master":
        kb = [
            [InlineKeyboardButton("File + Timestamp", callback_data="master_ts")],
            [InlineKeyboardButton("Timestamp", callback_data="master_ts")],
            [InlineKeyboardButton("B-Roll", callback_data="broll")],
            [InlineKeyboardButton("Captions", callback_data="captions")],
            [InlineKeyboardButton("360 Frame", callback_data="frame360")],
            [InlineKeyboardButton("Back", callback_data="back")],
        ]
        await q.edit_message_text("Master Editor\nPehle file bhejo.", reply_markup=InlineKeyboardMarkup(kb))
        return
    if data == "frame360":
        await q.edit_message_text("360 Frame\nFrame select ho gaya. Center / Zoom / Wide me video banegi.", reply_markup=back_home())
        return
    if data == "broll":
        await q.edit_message_text("B-Roll\nAb B-Roll wali video ya photo bhejo.", reply_markup=back_home())
        return
    if data == "captions":
        await q.edit_message_text("Captions ON ho gaye.", reply_markup=back_home())
        return
    await q.edit_message_text("Ye button Part 2 me poora hoga.", reply_markup=back_home())

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
