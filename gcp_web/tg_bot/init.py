import telebot

from gcp_web.settings import BASE_DIR, DEBUG, BOT_TOKEN

bot = telebot.TeleBot(BOT_TOKEN, parse_mode='html')
