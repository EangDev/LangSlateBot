import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
from deep_translator import GoogleTranslator

#this is the Token_id, you get from bot father from telegram
TOKEN_ID = os.environ('TOKEN_ID')

user_language = {}
DEFAULT_LANGUAGE = "English"
SUPPORTED_LANGUAGE = {
    "🇺🇸 English \n", 
    "🇰🇭 Khmer \n", 
    "🇨🇳 Chinese (simplified) \n", 
    "🇰🇷 Korean \n", 
    "🇷🇺 Russian \n", 
    "🇯🇵 Japanese \n", 
    "🇫🇷 French \n", 
    "🇩🇪 German \n", 
}

# /start command with buttons
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("Set Language 🌐", callback_data="set_language"),
            InlineKeyboardButton("Supported Languages 📖", callback_data="show_languages")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👋 Welcome to the LangTranslate_bot!\nSend any message to translate.\nOr choose an option:",
        reply_markup=reply_markup
    )

# Show supported languages
async def show_languages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.answer()
        message = update.callback_query.message
    else:
        message = update.message

    langs = "\n".join(SUPPORTED_LANGUAGE)
    await message.reply_text(f"🌍 Supported languages:\n ------------------------------------- \n{langs}")

# Show language selection buttons
async def show_language_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.answer()
        message = update.callback_query.message
    else:
        message = update.message

    keyboard = [
        [InlineKeyboardButton("🇺🇸 English", callback_data="English"),
         InlineKeyboardButton("🇰🇭 Khmer", callback_data="Khmer")],
        [InlineKeyboardButton("🇨🇳 Chinese (Simplified)", callback_data="Chinese (simplified)"),
         InlineKeyboardButton("🇰🇷 Korean", callback_data="Korean")],
        [InlineKeyboardButton("🇷🇺 Russian", callback_data="Russian"),
         InlineKeyboardButton("🇯🇵 Japanese", callback_data="Japanese")],
        [InlineKeyboardButton("🇫🇷 French", callback_data="French"),
         InlineKeyboardButton("🇩🇪 German", callback_data="German")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await message.reply_text("🌍 Choose your language:", reply_markup=reply_markup)

# Handle language selection buttons
async def set_language_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    chosen_lang = query.data.lower()
    user_language[query.from_user.id] = chosen_lang
    await query.edit_message_text(f"✅ Language set to: {chosen_lang.title()}")

# Translate incoming messages
async def translate_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    target_lang = user_language.get(user_id, DEFAULT_LANGUAGE)
    original_text = update.message.text
    try:
        translated = GoogleTranslator(source='auto', target=target_lang).translate(original_text)
        await update.message.reply_text(
            f"📄 Original:\n-------------------------------------\n{original_text}\n\n🌍 Translated to {target_lang.title()}:\n-------------------------------------\n{translated}")
    except Exception as e:
        await update.message.reply_text("❌ Translation failed.")
        print("Error:", e)

def main():
    app = ApplicationBuilder().token(TOKEN_ID).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, translate_text))

    # Start menu buttons
    app.add_handler(CallbackQueryHandler(show_language_buttons, pattern="^set_language$"))
    app.add_handler(CallbackQueryHandler(show_languages, pattern="^show_languages$"))

    # Language selection buttons
    app.add_handler(
        CallbackQueryHandler(
            set_language_button, 
            pattern=r"^(English|Khmer|Chinese \(simplified\)|Korean|Russian|Japanese|French|German)$")
        )

    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()

