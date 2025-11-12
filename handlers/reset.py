from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import MY_ID
from handlers.start import start

user_age_status = {}
verified_user_ids = set()

def get_reset_button(user_id):
    if user_id == MY_ID:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("🔁 ریست تست", callback_data="reset_test")]
        ])
    return None

async def ask_for_reset_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.delete()
    user_id = query.from_user.id

    if user_id != MY_ID:
        await query.message.reply_text("⛔ شما اجازه استفاده از این دکمه را ندارید.")
        return

    user_age_status.pop(user_id, None)
    context.user_data.clear()

    await query.message.reply_text("✅ تست ریست شد. حالا می‌تونی دوباره تاریخ تولد وارد کنی.")
    await start(update, context)

async def ask_for_reset_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.delete()
    await query.edit_message_reply_markup(reply_markup=None)

    user_id = query.from_user.id
    if user_id != MY_ID:
        await query.message.reply_text("⛔ شما اجازه استفاده از این دکمه را ندارید.")
        return

    await query.message.reply_text("🔐 لطفاً رمز تست را وارد کنید:")
    context.user_data["awaiting_reset_password"] = True

async def check_reset_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("awaiting_reset_password"):
        password = update.message.text
        await query.message.delete()
        user_id = update.effective_user.id

        if user_id != MY_ID:
            await update.message.reply_text("⛔ شما اجازه ریست ندارید.")
            context.user_data["awaiting_reset_password"] = False
            return

        if password == "*FA654zd#":
            user_age_status.pop(user_id, None)
            await update.message.reply_text("✅ وضعیت تست شما ریست شد. حالا می‌تونید دوباره تست کنید.")
        else:
            await update.message.reply_text("❌ رمز اشتباه است. ریست انجام نشد.")

        context.user_data["awaiting_reset_password"] = False
