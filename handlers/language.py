from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

async def setlanguage(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")]
    ]

    if update.callback_query:
        await update.callback_query.message.reply_text(
            "لطفاً زبان را انتخاب کنید:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await update.message.reply_text(
            "لطفاً زبان را انتخاب کنید:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
