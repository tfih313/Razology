from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters
from config import BOT_TOKEN
from handlers.start import start
from handlers.menu import handle_main_menu, handleabout
from handlers.birthdate import (
    set_language, handle_year_digit, handle_month_input,
    handle_day_input
)

from handlers.birthdate import handlebacktomonth
from handlers.birthdate import handlebacktoyear
from handlers.birthdate import handlebacktolanguage

from handlers.reset import (
    ask_for_reset_test, ask_for_reset_password, check_reset_password
)

app = ApplicationBuilder().token(BOT_TOKEN).build()

# دستورات
app.add_handler(CommandHandler("start", start))

# دکمه‌ها
app.add_handler(CallbackQueryHandler(set_language, pattern="^lang_"))
app.add_handler(CallbackQueryHandler(handle_year_digit, pattern="^digit_"))
app.add_handler(CallbackQueryHandler(handle_month_input, pattern="^month_"))
app.add_handler(CallbackQueryHandler(handle_day_input, pattern="^day_"))
app.add_handler(CallbackQueryHandler(ask_for_reset_test, pattern="^reset_test$"))
app.add_handler(CallbackQueryHandler(handle_main_menu, pattern="^menu_main$"))
app.add_handler(CallbackQueryHandler(handleabout, pattern="^menu_about$"))
app.add_handler(CallbackQueryHandler(handlebacktomonth, pattern="^back_to_month$"))
app.add_handler(CallbackQueryHandler(handlebacktoyear, pattern="^back_to_year$"))
app.add_handler(CallbackQueryHandler(handlebacktolanguage, pattern="^back_to_language$"))

# پیام متنی برای رمز ریست
app.add_handler(MessageHandler(filters.TEXT & filters.User(user_id=135614269), check_reset_password))

app.run_polling()

