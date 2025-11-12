from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import MY_ID
from utils.storage import user_data_store, save_user_data
from handlers.menu import show_main_menu

user_age_status = {}
verified_user_ids = set()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_record = user_data_store.get(str(user_id))

    if user_record:
        context.user_data["language"] = user_record.get("language", "fa")
        context.user_data["calendar_type"] = "gregorian" if user_record["language"] == "en" else "jalali"
        context.user_data["step"] = user_record.get("step", "language")
        user_age_status[user_id] = {
            "status": user_record.get("status", "new"),
            "birthdate": user_record.get("birthdate", None),
        }
        if user_record["status"] == "over":
            verified_user_ids.add(user_id)

    status_info = user_age_status.get(user_id)

    if user_id in verified_user_ids:
        await update.message.reply_text(
            "✅ شما قبلاً تأیید شده‌اید. در حال انتقال به منو...\n"
            "✅ You are already verified. Redirecting to menu..."
        )
        await show_main_menu(update, context)
        return

    if status_info and status_info["status"] == "under":
        await update.message.reply_text(
            "⛔ شما قبلاً وارد شده‌اید و هنوز زیر ۱۸ سال هستید.\n"
            "⛔ You have already entered and are still under 18."
        )
        return

    keyboard = [
        [InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")]
    ]

    if user_id == MY_ID:
        keyboard.append([InlineKeyboardButton("🔁 ریست تست", callback_data="reset_test")])

    await update.message.reply_text(
        "لطفاً زبان خود را انتخاب کنید:\nPlease choose your language:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
