import os
import telebot
from telebot.types import BotCommand, ChatMemberUpdated, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHANNEL_ID_RAW = os.environ.get("CHANNEL_ID", "")
ADMIN_ID = os.environ.get("ADMIN_ID")

if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN не найден")
if not ADMIN_ID:
    raise ValueError("ADMIN_ID не найден")

ADMIN_ID = int(ADMIN_ID)

try:
    CHANNEL_ID = int(CHANNEL_ID_RAW)
except ValueError:
    CHANNEL_ID = CHANNEL_ID_RAW if CHANNEL_ID_RAW else None

SECRET_CODE = "sosososossikkkkk123123ptp"
notification_subscribers: set = set()
contact_mode: set = set()

bot = telebot.TeleBot(TOKEN, parse_mode=None)


def main_keyboard():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("✉️ Написать администратору"))
    return kb

def cancel_keyboard():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("❌ Отмена"))
    return kb

def remove_keyboard():
    return ReplyKeyboardRemove()

def setup_commands():
    bot.set_my_commands([
        BotCommand("start", "Отправить анонимное сообщение"),
        BotCommand("help", "Как пользоваться ботом"),
    ])

def get_sender_info(user):
    name = (user.first_name or "") + (" " + user.last_name if user.last_name else "")
    name = name.strip() or "Без имени"
    username = f"@{user.username}" if user.username else "нет username"
    user_link = f'<a href="tg://user?id={user.id}">{name}</a>'
    return name, username, user_link

def channel_post_text(text):
    return f"🔒 <b>Анонимно</b>\n\n{text}"

def admin_notification(sender_info, user_id, content_description):
    name, username, user_link = sender_info
    return (
        "🔔 <b>Новое анонимное сообщение</b>\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>От кого:</b> {user_link}\n"
        f"🔗 <b>Username:</b> {username}\n"
        f"🆔 <b>ID:</b> <code>{user_id}</code>\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        f"💬 <b>Сообщение:</b>\n{content_description}"
    )

def broadcast_text_notification(sender_info, user_id, content_description):
    if not notification_subscribers:
        return
    text = admin_notification(sender_info, user_id, content_description)
    for sub_id in notification_subscribers:
        try:
            bot.send_message(sub_id, text, parse_mode="HTML")
        except Exception as e:
            print(f"[ERROR] notify {sub_id}: {e}")

def broadcast_photo_notification(photo_file_id, sender_info, user_id, content_description):
    if not notification_subscribers:
        return
    caption = admin_notification(sender_info, user_id, content_description)
    for sub_id in notification_subscribers:
        try:
            bot.send_photo(sub_id, photo_file_id, caption=caption, parse_mode="HTML")
        except Exception as e:
            print(f"[ERROR] notify photo {sub_id}: {e}")

def broadcast_video_notification(video_file_id, sender_info, user_id, content_description):
    if not notification_subscribers:
        return
    caption = admin_notification(sender_info, user_id, content_description)
    for sub_id in notification_subscribers:
        try:
            bot.send_video(sub_id, video_file_id, caption=caption, parse_mode="HTML")
        except Exception as e:
            print(f"[ERROR] notify video {sub_id}: {e}")

def broadcast_voice_notification(voice_file_id, sender_info, user_id, content_description):
    if not notification_subscribers:
        return
    caption = admin_notification(sender_info, user_id, content_description)
    for sub_id in notification_subscribers:
        try:
            bot.send_voice(sub_id, voice_file_id, caption=caption, parse_mode="HTML")
        except Exception as e:
            print(f"[ERROR] notify voice {sub_id}: {e}")

def broadcast_sticker_notification(sticker_file_id, sender_info, user_id, content_description):
    if not notification_subscribers:
        return
    text = admin_notification(sender_info, user_id, content_description)
    for sub_id in notification_subscribers:
        try:
            bot.send_sticker(sub_id, sticker_file_id)
            bot.send_message(sub_id, text, parse_mode="HTML")
        except Exception as e:
            print(f"[ERROR] notify sticker {sub_id}: {e}")

def broadcast_document_notification(doc_file_id, sender_info, user_id, content_description):
    if not notification_subscribers:
        return
    caption = admin_notification(sender_info, user_id, content_description)
    for sub_id in notification_subscribers:
        try:
            bot.send_document(sub_id, doc_file_id, caption=caption, parse_mode="HTML")
        except Exception as e:
            print(f"[ERROR] notify doc {sub_id}: {e}")

def check_channel():
    if not CHANNEL_ID:
        return False, "CHANNEL_ID не настроен"
    return True, None


@bot.my_chat_member_handler()
def on_my_chat_member(update: ChatMemberUpdated):
    chat = update.chat
    new_status = update.new_chat_member.status
    if chat.type in ("channel", "supergroup", "group"):
        if new_status in ("administrator", "member"):
            msg = (
                "✅ <b>Бот добавлен в канал/группу!</b>\n\n"
                f"📛 Название: <b>{chat.title}</b>\n"
                f"🆔 <b>CHANNEL_ID:</b> <code>{chat.id}</code>\n\n"
                "👆 Скопируй это число и обнови секрет <b>CHANNEL_ID</b>."
            )
        elif new_status in ("kicked", "left"):
            msg = f"⚠️ Бот удалён из чата: <b>{chat.title}</b> (<code>{chat.id}</code>)"
        else:
            return
        try:
            bot.send_message(ADMIN_ID, msg, parse_mode="HTML")
        except Exception as e:
            print(f"[ERROR] notify admin: {e}")


@bot.message_handler(commands=["start"])
def handle_start(message):
    if message.chat.type != "private":
        return
    contact_mode.discard(message.from_user.id)
    text = (
        "👋 Привет!\n\n"
        "Это бот <b>«Подслушано в школе»</b>.\n\n"
        "✉️ Отправь мне любое сообщение, и оно будет опубликовано в канале <b>анонимно</b> — никто не узнает, кто написал.\n\n"
        "📢 Канал: @school7podlysh\n\n"
        "Просто напиши что хочешь 👇"
    )
    bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=main_keyboard())


@bot.message_handler(commands=["help"])
def handle_help(message):
    if message.chat.type != "private":
        return
    text = (
        "ℹ️ <b>Как пользоваться</b>\n\n"
        "1. Напиши своё сообщение боту\n"
        "2. Бот опубликует его в канале <b>анонимно</b>\n"
        "3. Никто не узнает, что это написал ты\n\n"
        "Кнопка «✉️ Написать администратору» — отправить личное сообщение напрямую (не анонимно).\n\n"
        "Можно отправить: текст, фото, видео, голосовое, стикер и т.д."
    )
    bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=main_keyboard())


@bot.message_handler(content_types=["text"])
def handle_text(message):
    if message.chat.type != "private":
        return
    user_id = message.from_user.id
    text = message.text.strip()

    if text == SECRET_CODE:
        if user_id in notification_subscribers:
            notification_subscribers.discard(user_id)
            bot.send_message(
                message.chat.id,
                "🔕 Уведомления <b>выключены</b>.\n"
                "Ты больше не получаешь сообщения с именами отправителей.\n\n"
                "<i>Отправь код снова чтобы включить.</i>",
                parse_mode="HTML"
            )
        else:
            notification_subscribers.add(user_id)
            bot.send_message(
                message.chat.id,
                "🔔 Уведомления <b>включены</b>.\n"
                "Теперь ты будешь получать каждое анонимное сообщение с именем отправителя.\n\n"
                "<i>Отправь код снова чтобы выключить.</i>",
                parse_mode="HTML"
            )
        return

    if text in ("✉️ Написать администратору", "/contact"):
        contact_mode.add(user_id)
        bot.send_message(
            message.chat.id,
            "📝 Напиши своё сообщение — оно будет передано администратору <b>от твоего имени</b>.\n\n"
            "Нажми «❌ Отмена» чтобы отменить.",
            parse_mode="HTML",
            reply_markup=cancel_keyboard()
        )
        return

    if text == "❌ Отмена":
        contact_mode.discard(user_id)
        bot.send_message(message.chat.id, "Отменено.", reply_markup=main_keyboard())
        return

    if user_id in contact_mode:
        contact_mode.discard(user_id)
        sender_info = get_sender_info(message.from_user)
        name, username, user_link = sender_info
        admin_text = (
            "📩 <b>Личное сообщение от пользователя</b>\n"
            "━━━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>От кого:</b> {user_link}\n"
            f"🔗 <b>Username:</b> {username}\n"
            f"🆔 <b>ID:</b> <code>{user_id}</code>\n"
            "━━━━━━━━━━━━━━━━━━━\n"
            f"💬 <b>Сообщение:</b>\n{text}"
        )
        try:
            bot.send_message(ADMIN_ID, admin_text, parse_mode="HTML")
            bot.send_message(message.chat.id, "✅ Сообщение отправлено администратору!", reply_markup=main_keyboard())
        except Exception as e:
            bot.send_message(message.chat.id, f"⚠️ Не удалось отправить.\n<code>{e}</code>", parse_mode="HTML")
        return

    ok, _ = check_channel()
    if not ok:
        bot.send_message(message.chat.id, "⚠️ Бот ещё не настроен. Попробуй позже.")
        return

    sender_info = get_sender_info(message.from_user)
    try:
        bot.send_message(CHANNEL_ID, channel_post_text(text), parse_mode="HTML")
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Не удалось опубликовать.\n<code>{e}</code>", parse_mode="HTML")
        return

    broadcast_text_notification(sender_info, user_id, text)
    bot.send_message(message.chat.id, "✅ <b>Сообщение опубликовано анонимно!</b>", parse_mode="HTML")


@bot.message_handler(content_types=["photo"])
def handle_photo(message):
    if message.chat.type != "private":
        return
    user_id = message.from_user.id
    sender_info = get_sender_info(message.from_user)
    caption = message.caption or ""

    if user_id in contact_mode:
        contact_mode.discard(user_id)
        name, username, user_link = sender_info
        admin_caption = (
            f"📩 <b>Личное сообщение от пользователя</b>\n"
            f"━━━━━━━━━━━━━━━━━━━\n"
            f"👤 {user_link} | {username} | <code>{user_id}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━\n"
            + (caption if caption else "(фото без подписи)")
        )
        try:
            bot.send_photo(ADMIN_ID, message.photo[-1].file_id, caption=admin_caption, parse_mode="HTML")
            bot.send_message(message.chat.id, "✅ Фото отправлено администратору!", reply_markup=main_keyboard())
        except Exception as e:
            bot.send_message(message.chat.id, f"⚠️ Ошибка.\n<code>{e}</code>", parse_mode="HTML")
        return

    ok, _ = check_channel()
    if not ok:
        bot.send_message(message.chat.id, "⚠️ Бот ещё не настроен.")
        return

    ch_caption = channel_post_text(caption) if caption else "🔒 <b>Анонимно</b>"
    try:
        bot.send_photo(CHANNEL_ID, message.photo[-1].file_id, caption=ch_caption, parse_mode="HTML")
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Не удалось опубликовать.\n<code>{e}</code>", parse_mode="HTML")
        return

    broadcast_photo_notification(message.photo[-1].file_id, sender_info, user_id, caption or "(фото без подписи)")
    bot.send_message(message.chat.id, "✅ <b>Фото опубликовано анонимно!</b>", parse_mode="HTML")


@bot.message_handler(content_types=["video"])
def handle_video(message):
    if message.chat.type != "private":
        return
    user_id = message.from_user.id
    sender_info = get_sender_info(message.from_user)
    caption = message.caption or ""

    if user_id in contact_mode:
        contact_mode.discard(user_id)
        name, username, user_link = sender_info
        admin_caption = (
            f"📩 <b>Личное сообщение</b>\n👤 {user_link} | {username}\n"
            + (caption if caption else "(видео без подписи)")
        )
        try:
            bot.send_video(ADMIN_ID, message.video.file_id, caption=admin_caption, parse_mode="HTML")
            bot.send_message(message.chat.id, "✅ Видео отправлено администратору!", reply_markup=main_keyboard())
        except Exception as e:
            bot.send_message(message.chat.id, f"⚠️ Ошибка.\n<code>{e}</code>", parse_mode="HTML")
        return

    ok, _ = check_channel()
    if not ok:
        bot.send_message(message.chat.id, "⚠️ Бот ещё не настроен.")
        return

    ch_caption = channel_post_text(caption) if caption else "🔒 <b>Анонимно</b>"
    try:
        bot.send_video(CHANNEL_ID, message.video.file_id, caption=ch_caption, parse_mode="HTML")
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Не удалось опубликовать.\n<code>{e}</code>", parse_mode="HTML")
        return

    broadcast_video_notification(message.video.file_id, sender_info, user_id, caption or "(видео без подписи)")
    bot.send_message(message.chat.id, "✅ <b>Видео опубликовано анонимно!</b>", parse_mode="HTML")


@bot.message_handler(content_types=["voice"])
def handle_voice(message):
    if message.chat.type != "private":
        return
    user_id = message.from_user.id
    sender_info = get_sender_info(message.from_user)

    if user_id in contact_mode:
        contact_mode.discard(user_id)
        name, username, user_link = sender_info
        try:
            bot.send_voice(ADMIN_ID, message.voice.file_id,
                           caption=f"📩 <b>Личное голосовое</b>\n👤 {user_link} | {username}",
                           parse_mode="HTML")
            bot.send_message(message.chat.id, "✅ Голосовое отправлено администратору!", reply_markup=main_keyboard())
        except Exception as e:
            bot.send_message(message.chat.id, f"⚠️ Ошибка.\n<code>{e}</code>", parse_mode="HTML")
        return

    ok, _ = check_channel()
    if not ok:
        bot.send_message(message.chat.id, "⚠️ Бот ещё не настроен.")
        return

    try:
        bot.send_voice(CHANNEL_ID, message.voice.file_id, caption="🔒 <b>Анонимно</b> 🎙", parse_mode="HTML")
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Не удалось опубликовать.\n<code>{e}</code>", parse_mode="HTML")
        return

    broadcast_voice_notification(message.voice.file_id, sender_info, user_id, "(голосовое сообщение)")
    bot.send_message(message.chat.id, "✅ <b>Голосовое опубликовано анонимно!</b>", parse_mode="HTML")


@bot.message_handler(content_types=["sticker"])
def handle_sticker(message):
    if message.chat.type != "private":
        return
    user_id = message.from_user.id
    sender_info = get_sender_info(message.from_user)

    if user_id in contact_mode:
        contact_mode.discard(user_id)
        name, username, user_link = sender_info
        try:
            bot.send_sticker(ADMIN_ID, message.sticker.file_id)
            bot.send_message(ADMIN_ID, f"📩 <b>Личный стикер</b>\n👤 {user_link} | {username}", parse_mode="HTML")
            bot.send_message(message.chat.id, "✅ Стикер отправлен администратору!", reply_markup=main_keyboard())
        except Exception as e:
            bot.send_message(message.chat.id, f"⚠️ Ошибка.\n<code>{e}</code>", parse_mode="HTML")
        return

    ok, _ = check_channel()
    if not ok:
        bot.send_message(message.chat.id, "⚠️ Бот ещё не настроен.")
        return

    try:
        bot.send_sticker(CHANNEL_ID, message.sticker.file_id)
        bot.send_message(CHANNEL_ID, "🔒 <b>Анонимно</b>", parse_mode="HTML")
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Не удалось опубликовать.\n<code>{e}</code>", parse_mode="HTML")
        return

    broadcast_sticker_notification(message.sticker.file_id, sender_info, user_id, "(стикер)")
    bot.send_message(message.chat.id, "✅ <b>Стикер опубликован анонимно!</b>", parse_mode="HTML")


@bot.message_handler(content_types=["document"])
def handle_document(message):
    if message.chat.type != "private":
        return
    user_id = message.from_user.id
    sender_info = get_sender_info(message.from_user)
    caption = message.caption or ""

    if user_id in contact_mode:
        contact_mode.discard(user_id)
        name, username, user_link = sender_info
        try:
            bot.send_document(ADMIN_ID, message.document.file_id,
                               caption=f"📩 <b>Личный файл</b>\n👤 {user_link} | {username}\n" + caption,
                               parse_mode="HTML")
            bot.send_message(message.chat.id, "✅ Файл отправлен администратору!", reply_markup=main_keyboard())
        except Exception as e:
            bot.send_message(message.chat.id, f"⚠️ Ошибка.\n<code>{e}</code>", parse_mode="HTML")
        return

    ok, _ = check_channel()
    if not ok:
        bot.send_message(message.chat.id, "⚠️ Бот ещё не настроен.")
        return

    ch_caption = channel_post_text(caption) if caption else "🔒 <b>Анонимно</b>"
    try:
        bot.send_document(CHANNEL_ID, message.document.file_id, caption=ch_caption, parse_mode="HTML")
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Не удалось опубликовать.\n<code>{e}</code>", parse_mode="HTML")
        return

    broadcast_document_notification(message.document.file_id, sender_info, user_id, caption or "(файл без подписи)")
    bot.send_message(message.chat.id, "✅ <b>Файл опубликован анонимно!</b>", parse_mode="HTML")


if __name__ == "__main__":
    notification_subscribers.add(ADMIN_ID)
    setup_commands()
    print(f"Бот запущен. CHANNEL_ID={CHANNEL_ID}, ADMIN_ID={ADMIN_ID}")
    bot.infinity_polling(timeout=10, long_polling_timeout=5)