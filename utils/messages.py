MESSAGES = {
    "main_menu": {
        "fa": "لطفاً یکی از گزینه‌های زیر را انتخاب کنید:",
        "en": "Please choose one of the following options:"
    }
}

def get_message(key, lang="fa"):
    return MESSAGES.get(key, {}).get(lang, "پیام یافت نشد / Message not found")
