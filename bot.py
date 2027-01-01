import os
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

def main_menu():
    kb = []
    kb.append([InlineKeyboardButton("Social Media Downloader", callback_data="downloader")])
    kb.append([InlineKeyboardButton("Master Editor", callback_data="master")])
    kb.append([InlineKeyboardButton("Help & Settings", callback_data="help")])
    return InlineKeyboardMarkup(kb)

def back_home():
    kb = []
    kb.append([InlineKeyboardButton("Back", callback_data="back")])
    kb.append([InlineKeyboardButton("Home", callback_data="home")])
    return InlineKeyboardMarkup(kb)

async def start(update, context):
    txt = "Podcast Studio Board\nFree\nPaste a video link or choose a tool.\nOwner: Muhammad Usman"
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
    if data == "back":
        await start(update, context)
        return
    if data == "home":
        await start(update, context)
        return
    if data == "downloader":
        await q.edit_message_text("Social Media Downloader\nLink bhejo.", reply_markup=back_home())
        return
    if data == "master":
        await q.edit_message_text("Master Editor\nPehle file ya link bhejo.", reply_markup=back_home())
        return
    if data == "help":
        await q.edit_message_text("Help & Settings", reply_markup=back_home())
        return

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
