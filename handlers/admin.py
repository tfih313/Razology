from utils.storage import user_data_store
from datetime import datetime
from config import MY_ID
from telegram import Update
from telegram.ext import ContextTypes

def get_user_dashboard():
    dashboard = []
    today = datetime.now().date()

    for user_id, data in user_data_store.items():
        birthdate_str = data.get("birthdate")
        birthdate = datetime.fromisoformat(birthdate_str).date() if birthdate_str else None

        if birthdate:
            age = today.year - birthdate.year - (
                (today.month, today.day) < (birthdate.month, birthdate.day)
            )
        else:
            age = "?"

        dashboard.append({
            "user_id": user_id,
            "language": data.get("language", "fa"),
            "birthdate": birthdate_str or "❌",
            "age": age,
            "status": data.get("status", "❌")
        })

    return dashboard

async def show_dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != MY_ID:
        await update.message.reply_text("⛔ فقط مدیر می‌تونه داشبورد رو ببینه.")
        return

    dashboard = get_user_dashboard()
    if not dashboard:
        await update.message.reply_text("هیچ کاربری ثبت نشده.")
        return

    lines = ["📊 داشبورد کاربران:\n"]
    for user in dashboard:
        lines.append(
            f"👤 {user['user_id']}\n"
            f"🌐 زبان: {user['language']}\n"
            f"📅 تولد: {user['birthdate']}\n"
            f"🎂 سن: {user['age']}\n"
            f"✅ وضعیت: {user['status']}\n"
            "----------------------"
        )

    await update.message.reply_text("\n".join(lines))

