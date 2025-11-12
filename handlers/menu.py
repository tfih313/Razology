from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from utils.messages import get_message

async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("language", "fa")
    chat_id = update.effective_chat.id

    if lang == "fa":
        keyboard = [
            [InlineKeyboardButton("📋 منو اصلی ", callback_data="menu_main")],
            [InlineKeyboardButton("ℹ️ درباره ربات", callback_data="menu_about")],
            [InlineKeyboardButton("📞 ارتباط با سازنده", url="https://t.me/YourUsername")]
        ]
        text = "لطفاً یکی از گزینه‌های زیر را انتخاب کنید:"
    else:
        keyboard = [
            [InlineKeyboardButton("📋 Menu", callback_data="menu_main")],
            [InlineKeyboardButton("ℹ️ About the Bot", callback_data="menu_about")],
            [InlineKeyboardButton("📞 Contact Developer", url="https://t.me/YourUsername")]
        ]
        text = "Please choose one of the following options:"

    await context.bot.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("language", "fa")

    if update.callback_query:
        query = update.callback_query
        await query.answer()
        await query.message.delete()
        msg = get_message("main_menu", lang)
        keyboard = [
            [InlineKeyboardButton("گزینه ۱ / Option 1", callback_data="opt1")],
            [InlineKeyboardButton("راهنما / Help", callback_data="help")]
        ]
        await query.message.reply_text(msg, reply_markup=InlineKeyboardMarkup(keyboard))

    elif update.message:
        await query.message.delete()
        msg = get_message("main_menu", lang)
        keyboard = [
            [InlineKeyboardButton("گزینه ۱ / Option 1", callback_data="opt1")],
            [InlineKeyboardButton("راهنما / Help", callback_data="help")]
        ]
        await update.message.reply_text(msg, reply_markup=InlineKeyboardMarkup(keyboard))

    else:
        await update.effective_chat.send_message("خطا در دریافت ورودی.\nInput error.")

async def handleabout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.delete()

    lang = context.user_data.get("language", "fa")

    if lang == "fa":
        text = (
            "این ربات با هدف ارتقای کیفیت روابط زناشویی طراحی شده و اطلاعات علمی، آموزشی و فرهنگی درباره پوزیشن‌های جنسی، ارتباط مؤثر، و بهبود تجربه مشترک ارائه می‌دهد.\n\n"
            "🔸 مناسب زوج‌های متأهل و افراد بالای ۱۸ سال\n"
            "🔸 آموزش تصویری و متنی با زبان ساده و محترمانه\n"
            "🔸 نکات روانشناسی، فیزیکی و ارتباطی برای افزایش رضایت\n"
            "🔸 حفظ حریم خصوصی کاربران در تمام مراحل استفاده\n\n"
            "📌 محتوای این ربات صرفاً جنبه آموزشی دارد و با رعایت اصول اخلاقی و فرهنگی ارائه می‌شود."
        )
    else:
        text = (
            "This bot is designed to improve the quality of marital relationships by providing scientific, educational, and cultural information about sexual positions, effective communication, and enhancing shared experiences.\n\n"
            "🔸 Suitable for married couples and individuals over 18\n"
            "🔸 Visual and textual education in simple and respectful language\n"
            "🔸 Psychological, physical, and relational tips for increased satisfaction\n"
            "🔸 User privacy is protected throughout usage\n\n"
            "📌 All content is educational and presented with ethical and cultural sensitivity."
        )

    await query.message.reply_text(text)
