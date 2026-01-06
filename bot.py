import telebot
import random
import time
import os

TOKEN = os.getenv("TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

bot = telebot.TeleBot(TOKEN)

players = []
max_players = 0
registration_open = False


def is_admin(message):
    return message.from_user.id == ADMIN_ID


# ▶️ Запуск набора
@bot.message_handler(commands=['wheel_start'])
def wheel_start(message):
    global players, max_players, registration_open

    if not is_admin(message):
        return

    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        bot.reply_to(message, "Используй: /wheel_start 10")
        return

    players = []
    max_players = int(parts[1])
    registration_open = True

    bot.send_message(
        message.chat.id,
        f"🎡 КОЛЕСО ФОРТУНЫ\n\n"
        f"Набор открыт!\n"
        f"Первые {max_players} человек напишите:\n"
        f"/join"
    )


# ➕ Вход участника
@bot.message_handler(commands=['join'])
def join(message):
    global registration_open

    if not registration_open:
        return

    user = message.from_user
    name = f"@{user.username}" if user.username else user.first_name

    if name in players:
        bot.reply_to(message, "Ты уже участвуешь")
        return

    if len(players) >= max_players:
        bot.reply_to(message, "Набор уже закрыт")
        return

    players.append(name)
    bot.reply_to(message, "✅ Ты в игре!")

    if len(players) == max_players:
        registration_open = False
        text = "📋 УЧАСТНИКИ:\n\n"
        for i, p in enumerate(players, 1):
            text += f"{i}. {p}\n"
        bot.send_message(message.chat.id, text)


# 🎡 Прокрут колеса
@bot.message_handler(commands=['spin'])
def spin(message):
    if not is_admin(message):
        return

    if len(players) < 2:
        bot.send_message(message.chat.id, "Недостаточно игроков")
        return

    bot.send_message(message.chat.id, "🎡 Колесо крутится...")
    time.sleep(2)

    eliminated = random.choice(players)
    index = players.index(eliminated) + 1
    players.remove(eliminated)

    bot.send_message(
        message.chat.id,
        f"❌ Выбыл участник:\n"
        f"{index}. {eliminated}"
    )

    if len(players) == 1:
        bot.send_message(
            message.chat.id,
            f"🏆 ПОБЕДИТЕЛЬ:\n{players[0]}"
        )
        players.clear()
    else:
        text = "🔁 Остались:\n\n"
        for i, p in enumerate(players, 1):
            text += f"{i}. {p}\n"
        bot.send_message(message.chat.id, text)


bot.polling(none_stop=True)
