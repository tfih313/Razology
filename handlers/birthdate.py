from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import MY_ID
from utils.storage import user_data_store, save_user_data
import jdatetime
from datetime import datetime
from handlers.menu import show_main_menu
from handlers.language import setlanguage

async def set_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.delete()

    lang = query.data.split("_")[1]
    context.user_data["language"] = lang
    context.user_data["calendar_type"] = "gregorian" if lang == "en" else "jalali"
    context.user_data["step"] = "year"
    context.user_data["year_digits"] = []

    user_id = update.effective_user.id
    user_data_store[str(user_id)] = {
        **user_data_store.get(str(user_id), {}),
        "language": lang
    }
    save_user_data(user_data_store)

    await send_year_digit_prompt(query.message, context)

async def send_year_digit_prompt(message, context):
    lang = context.user_data.get("language", "fa")
    context.user_data["year_digits"] = []
    context.user_data["step"] = "year"
    context.user_data["year_keyboard_sent"] = True

    prompt = (
        f"📅 لطفا سال تولد خود را وارد کنید:\nمثلاً: 1375 شمسی"
        if lang == "fa"
        else f"📅 Please enter your birth year:\n example: 1997 AD"
    )

    back_text = "🔙 بازگشت" if lang == "fa" else "🔙 Back"

    keyboard = [
        [InlineKeyboardButton(str(i), callback_data=f"digit_{i}") for i in row]
        for row in [[1, 2, 3], [4, 5, 6], [7, 8, 9], [0]]
    ]

    keyboard.append([InlineKeyboardButton(back_text, callback_data="back_to_language")])

    await message.reply_text(prompt, reply_markup=InlineKeyboardMarkup(keyboard))

async def handle_year_digit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.delete()
    digit = query.data.split("_")[1]

    digits = context.user_data.get("year_digits", [])
    digits.append(digit)
    context.user_data["year_digits"] = digits

    if len(digits) == 4:
        year = int("".join(digits))
        context.user_data["birth_year"] = year
        context.user_data["step"] = "month"
        context.user_data["year_keyboard_sent"] = False
        await send_month_prompt(query.message, context)

async def send_month_prompt(message, context):
    lang = context.user_data["language"]
    text = "📅 لطفاً ماه تولد را انتخاب کنید:" if lang == "fa" else "📅 Please select your birth month:"
    back_text = "🔙 بازگشت" if lang == "fa" else "🔙 Back"
    keyboard = [
        [InlineKeyboardButton(month, callback_data=f"month_{month}") for month in months],
        [InlineKeyboardButton(back_text, callback_data="back_to_year")]
    ]
    await message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def handle_month_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    month = int(query.data.split("_")[1])
    context.user_data["birth_month"] = month
    context.user_data["step"] = "day"
    await query.message.delete()
    await send_day_prompt(query.message, context)

async def send_day_prompt(message, context):
    lang = context.user_data["language"]
    text = "📅 لطفاً روز تولد را انتخاب کنید:" if lang == "fa" else "📅 Please select your birth day:"
    back_text = "🔙 بازگشت" if lang == "fa" else "🔙 Back"
    keyboard = [
        [InlineKeyboardButton(day, callback_data=f"day_{day}") for day in days],
        [InlineKeyboardButton(back_text, callback_data="back_to_month")]
    ]
    await message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def handle_day_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    day = int(query.data.split("_")[1])
    context.user_data["birth_day"] = day
    await query.message.delete()
    await check_age_and_continue(update, context)

user_age_status = {}
verified_user_ids = set()

async def check_age_and_continue(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("language", "fa")
    calendar = context.user_data.get("calendar_type", "jalali")
    year = context.user_data.get("birth_year")
    month = context.user_data.get("birth_month")
    day = context.user_data.get("birth_day")
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    if not all([year, month, day]):
        text = "❌ اطلاعات تولد ناقص است." if lang == "fa" else "❌ Incomplete birthdate."
        await context.bot.send_message(chat_id=chat_id, text=text)
        return

    try:
        if calendar == "jalali":
            birthdate_shamsi = jdatetime.date(year, month, day)
            birthdate_miladi = birthdate_shamsi.togregorian()
        else:
            birthdate_miladi = datetime(year, month, day).date()
    except ValueError:
        text = "❌ تاریخ تولد نامعتبر است." if lang == "fa" else "❌ Invalid birthdate."
        await context.bot.send_message(chat_id=chat_id, text=text)
        return

    today = datetime.now().date()
    age = today.year - birthdate_miladi.year - (
        (today.month, today.day) < (birthdate_miladi.month, birthdate_miladi.day)
    )

    if age < 18:
        user_age_status[user_id] = {
            "status": "under",
            "birthdate": birthdate_miladi.isoformat()
        }
        context.user_data["age_status"] = "under"
        text = (
            "⛔ شما هنوز به ۱۸ سال نرسیده‌اید. لطفاً در آینده دوباره مراجعه کنید."
            if lang == "fa"
            else "⛔ You are still under 18. Please come back later."
        )
    else:
        user_age_status[user_id] = {
            "status": "over",
            "birthdate": birthdate_miladi.isoformat()
        }
        context.user_data["age_status"] = "over"
        text = (
            "✅ ورود موفقیت آمیز بود. خوش آمدید!"
            if lang == "fa"
            else "✅ Login was successful. Welcome!"
        )

    user_data_store[str(user_id)] = {
        "language": lang,
        "birthdate": birthdate_miladi.isoformat(),
        "status": user_age_status[user_id]["status"]
    }
    save_user_data(user_data_store)

    if user_id not in verified_user_ids:
        verified_user_ids.add(user_id)

    await context.bot.send_message(chat_id=chat_id, text=text)
    await show_main_menu(update, context)

async def handlebacktomonth(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.delete()
    await sendmonthprompt(query.message, context)

async def handlebacktoyear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.delete()
    await sendyeardigit_prompt(query.message, context)

async def handlebacktolanguage(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.delete()
    await setlanguage(update, context)
