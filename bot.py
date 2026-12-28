import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("BOT_TOKEN")

FREE_LIMIT = 3
users = {}

def get_user(user_id):
    if user_id not in users:
        users[user_id] = {"free_left": FREE_LIMIT, "paid": False, "step": None}
    return users[user_id]

def main_menu():
    keyboard = [
        [InlineKeyboardButton("⬇️ Downloader", callback_data="downloader"),
         InlineKeyboardButton("📝 Transcript", callback_data="transcript")],
        [InlineKeyboardButton("🎬 Master Editor", callback_data="master"),
         InlineKeyboardButton("✂️ AI Clipper", callback_data="clipper")],
        [InlineKeyboardButton("📈 Viral Analysis", callback_data="viral"),
         InlineKeyboardButton("✨ Enhance", callback_data="enhance")],
        [InlineKeyboardButton("📁 My Jobs", callback_data="jobs"),
         InlineKeyboardButton("❓ Help", callback_data="help")],
        [InlineKeyboardButton("🔑 Enter Access Key", callback_data="redeem")],
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_user(update.effective_user.id)
    text = (
        "👋 خوش آمدید! Podcast Clipper Pro میں\n\n"
        f"آپ کے پاس {user['free_left']} فری استعمال باقی ہیں۔\n"
        "نیچے سے کوئی بھی آپشن چنیں۔\n"
        "پہلے Downloader سے لنک بھیج کر چیک کریں۔"
    )
    if update.message:
        await update.message.reply_text(text, reply_markup=main_menu())
    else:
        await update.callback_query.edit_message_text(text, reply_markup=main_menu())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = get_user(query.from_user.id)
    data = query.data

    if data == "redeem":
        user["step"] = "redeem"
        await query.edit_message_text(
            "🔑 اپنا Access Key بھیجیں:\nمثال: PRO-1234",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ واپس", callback_data="back")]])
        )
        return
    if data == "back":
        user["step"] = None
        await start(update, context)
        return
    if data == "help":
        await query.edit_message_text(
            "❓ Help\n\n1. Downloader دبائیں\n2. یوٹیوب / انسٹا / ٹک ٹاک لنک بھیجیں\n3. بوٹ ویڈیو ڈاؤن لوڈ کرے گا\n\nفری: 3 بار\nپھر Access Key چاہیے ہوگی۔",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ واپس", callback_data="back")]])
        )
        return
    if data == "jobs":
        await query.edit_message_text(
            "📁 My Jobs\nابھی کوئی جاب نہیں ہے۔\nپہلے Downloader سے لنک بھیجیں۔",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ واپس", callback_data="back")]])
        )
        return

    # باقی بٹنوں کے لیے فری چیک
    if not user["paid"] and user["free_left"] <= 0:
        await query.edit_message_text(
            "⚠️ آپ کے 3 فری استعمال ختم ہو گئے ہیں۔\n\n🔑 Access Key ڈالیں یا نیا کوڈ لیں۔",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔑 Enter Access Key", callback_data="redeem")],
                [InlineKeyboardButton("⬅️ واپس", callback_data="back")]
            ])
        )
        return

    user["step"] = data
    names = {
        "downloader": "⬇️ Downloader",
        "transcript": "📝 Transcript",
        "master": "🎬 Master Editor",
        "clipper": "✂️ AI Clipper",
        "viral": "📈 Viral Analysis",
        "enhance": "✨ Enhance",
    }
    await query.edit_message_text(
        f"{names.get(data, data)} چنا گیا ہے۔\n\nاب اپنا لنک یا ٹیکسٹ یہیں بھیج دیں۔",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ واپس", callback_data="back")]])
    )

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_user(update.effective_user.id)
    text = update.message.text.strip()

    if user.get("step") == "redeem":
        if text.startswith("PRO-"):
            user["paid"] = True
            user["step"] = None
            await update.message.reply_text("✅ مبارک ہو! آپ کا Pro آن ہو گیا ہے۔ اب لامحدود استعمال کریں۔", reply_markup=main_menu())
        else:
            await update.message.reply_text("❌ غلط Key ہے۔ دوبارہ صحیح Key بھیجیں، مثال: PRO-1234")
        return

    if user.get("step") in ["downloader", "transcript", "master", "clipper", "viral", "enhance"]:
        if not user["paid"]:
            if user["free_left"] <= 0:
                await update.message.reply_text("⚠️ فری ختم ہو گئے ہیں۔ Access Key ڈالیں۔", reply_markup=main_menu())
                return
            user["free_left"] -= 1
        await update.message.reply_text(
            f"✅ مل گیا ہے!\nآپ کا لنک / ٹیکسٹ مل گیا ہے۔\nباقی فری: {user['free_left']}\n\nابھی ڈیمو ورژن میں ہے، اگلے سٹیپ میں ڈاؤن لوڈ آن کریں گے۔",
            reply_markup=main_menu()
        )
        return

    await update.message.reply_text("نیچے مینیو سے کوئی آپشن چنیں۔", reply_markup=main_menu())

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    print("Bot chal raha hai...")
    app.run_polling()

if __name__ == "__main__":
    main()
