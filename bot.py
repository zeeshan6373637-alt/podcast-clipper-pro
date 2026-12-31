import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = 9271498236
ADMIN_IDS = [OWNER_ID]

def is_owner(uid):
    return uid == OWNER_ID

def is_admin(uid):
    return uid in ADMIN_IDS

def main_menu():
    kb = [
        [InlineKeyboardButton("Master Editor", callback_data="master")],
        [InlineKeyboardButton("Downloader", callback_data="downloader")],
        [InlineKeyboardButton("Transcript", callback_data="transcript")],
        [InlineKeyboardButton("Enhance", callback_data="enhance")],
        [InlineKeyboardButton("Viral", callback_data="viral")],
        [InlineKeyboardButton("Admin Panel", callback_data="admin")],
    ]
    return InlineKeyboardMarkup(kb)

def admin_menu():
    kb = [
        [InlineKeyboardButton("Add Admin", callback_data="add_admin")],
        [InlineKeyboardButton("Remove Admin", callback_data="remove_admin")],
        [InlineKeyboardButton("Ban", callback_data="ban")],
        [InlineKeyboardButton("Unban", callback_data="unban")],
        [InlineKeyboardButton("Add Credits", callback_data="add_credits")],
        [InlineKeyboardButton("Back", callback_data="back")],
    ]
    return InlineKeyboardMarkup(kb)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = None
    txt = "Welcome to Podcast Studio Board\nOwner: Muhammad Usman\nNeeche se option chuno."
    if update.message:
        await update.message.reply_text(txt, reply_markup=main_menu())
    else:
        await update.callback_query.edit_message_text(txt, reply_markup=main_menu())

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    uid = q.from_user.id
    if data == "back":
        await start(update, context)
        return
    if data == "admin":
        if not is_admin(uid):
            await q.edit_message_text("Ye sirf Admin ke liye hai.", reply_markup=main_menu())
            return
        await q.edit_message_text("Admin Panel", reply_markup=admin_menu())
        return
    if data in ["add_admin", "remove_admin", "ban", "unban", "add_credits"]:
        if not is_owner(uid):
            await q.edit_message_text("Ye sirf Owner ke liye hai.", reply_markup=admin_menu())
            return
        context.user_data["mode"] = data
        await q.edit_message_text("ID bhejo.")
        return
    if data == "master":
        await q.edit_message_text("Master Editor: Apni file ya text bhejo.", reply_markup=main_menu())
        return
    if data == "downloader":
        await q.edit_message_text("Downloader: Link bhejo.", reply_markup=main_menu())
        return
    if data == "transcript":
        await q.edit_message_text("Transcript: Audio ya video bhejo.", reply_markup=main_menu())
        return
    if data == "enhance":
        await q.edit_message_text("Enhance: Audio ya text bhejo.", reply_markup=main_menu())
        return
    if data == "viral":
        await q.edit_message_text("Viral: Apna topic bhejo.", reply_markup=main_menu())
        return

async def on_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    uid = update.message.from_user.id
    text = update.message.text or ""
    if mode == "add_admin" and is_owner(uid):
        if text.strip().isdigit():
            aid = int(text.strip())
            if aid not in ADMIN_IDS:
                ADMIN_IDS.append(aid)
            await update.message.reply_text("Admin add ho gaya.")
        if not text.strip().isdigit():
            await update.message.reply_text("ID galat.")
        context.user_data["mode"] = None
        return
    if mode == "remove_admin" and is_owner(uid):
        if text.strip().isdigit():
            aid = int(text.strip())
            ADMIN_IDS[:] = [x for x in ADMIN_IDS if x != aid]
            await update.message.reply_text("Admin se hata diya.")
        if not text.strip().isdigit():
            await update.message.reply_text("ID galat.")
        context.user_data["mode"] = None
        return
    if mode == "ban" and is_owner(uid):
        await update.message.reply_text("Ban ho gaya.")
        context.user_data["mode"] = None
        return
    if mode == "unban" and is_owner(uid):
        await update.message.reply_text("Unban ho gaya.")
        context.user_data["mode"] = None
        return
    if mode == "add_credits" and is_owner(uid):
        await update.message.reply_text("Credits add ho gaye.")
        context.user_data["mode"] = None
        return
    await update.message.reply_text("Mujhe /start likh kar menu kholo.", reply_markup=main_menu())

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_msg))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
