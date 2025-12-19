import telebot
import time
from telebot import types

TOKEN = "8246876304:AAGfSdGpgv-yLlOk6PcAzruUCQRH9Y28ocE"
ADMIN_ID =7258687202
QR_IMAGE_PATH = "qr.jpg"

bot = telebot.TeleBot(TOKEN)

users = {}

def get_user(uid):
    if uid not in users:
        users[uid] = {
            "balance": 0,
            "last_bonus": 0,
            "upi": ""
        }
    return users[uid]

@bot.message_handler(commands=["start"])
def start(m):
    get_user(m.from_user.id)
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("➕ Deposit", "💸 Withdraw")
    kb.add("🎁 Bonus", "💰 Balance")
    kb.add("📤 Add UPI")
    bot.send_message(m.chat.id, "Welcome", reply_markup=kb)

@bot.message_handler(func=lambda m: m.text == "💰 Balance")
def balance(m):
    u = get_user(m.from_user.id)
    bot.send_message(m.chat.id, f"Balance: ₹{u['balance']}")

@bot.message_handler(func=lambda m: m.text == "🎁 Bonus")
def bonus(m):
    u = get_user(m.from_user.id)
    now = time.time()
    if now - u["last_bonus"] < 86400:
        bot.send_message(m.chat.id, "24h baad try karo")
        return
    u["balance"] += 10
    u["last_bonus"] = now
    bot.send_message(m.chat.id, "₹10 bonus added")

@bot.message_handler(func=lambda m: m.text == "📤 Add UPI")
def ask_upi(m):
    bot.send_message(m.chat.id, "Apna UPI ID bhejo")

@bot.message_handler(func=lambda m: "@" in m.text)
def save_upi(m):
    u = get_user(m.from_user.id)
    u["upi"] = m.text
    bot.send_message(m.chat.id, "UPI saved")

@bot.message_handler(func=lambda m: m.text == "➕ Deposit")
def deposit(m):
    with open(QR_IMAGE_PATH, "rb") as qr:
        bot.send_photo(m.chat.id, qr, caption="QR scan karo aur payment karo\nScreenshot yahin bhejo")

@bot.message_handler(content_types=["photo"])
def photo(m):
    bot.forward_message(ADMIN_ID, m.chat.id, m.message_id)
    bot.send_message(m.chat.id, "Screenshot admin ko bhej diya")

@bot.message_handler(func=lambda m: m.text == "💸 Withdraw")
def withdraw(m):
    u = get_user(m.from_user.id)
    if u["balance"] <= 0:
        bot.send_message(m.chat.id, "Balance nahi hai")
    elif not u["upi"]:
        bot.send_message(m.chat.id, "Pehle UPI add karo")
    else:
        amt = u["balance"]
        u["balance"] = 0
        bot.send_message(m.chat.id, f"Withdraw request sent\nAmount: ₹{amt}")
        bot.send_message(ADMIN_ID, f"Withdraw\nUser: {m.from_user.id}\nAmount: ₹{amt}\nUPI: {u['upi']}")

bot.infinity_polling()
