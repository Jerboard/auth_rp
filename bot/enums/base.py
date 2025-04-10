from enum import Enum


# Команды меню
class MenuCommand(Enum):
    START = ('start', 'Перезапустить')
    PAY = ('pay', 'Оплата')
    SUB = ('sub', 'Подписка')
    PROFILE = ('profile', 'Настройки')
    INSTRUCTION = ('instruction', 'Инструкции')
    HELP = ('help', 'Помощь')
    
    def __init__(self, command, label):
        self.command = command
        self.label = label


# Команды меню
class UserStatus(str, Enum):
    NEW = 'new'
    SUBSCRIBER = 'subscriber'
    UNSUBSCRIBED = 'unsubscribed'


# Типы тарифов
class TariffType(str, Enum):
    PRIVATE = 'private'
    CORPORATE = 'corporate'


# Типы тарифов
class SubType(str, Enum):
    FREE = 'free'
    PAID = 'paid'


# Ключи словарей
class Key(str, Enum):
    END_SUB = 'end_sub'
    NEXT_STEP = 'next_step'
    PAYMENT = 'payment'
    EDIT_USER = 'edit_user'


# Ключи планировщика
class SchedulerId(str, Enum):
    CHECK_SUB = 'check_sub'


# Ключи к напоминаниям о конце подписки
class NoticeKey(str, Enum):
    DAYS_5 = 'days_5'
    DAYS_3 = 'days_3'
    DAYS_1 = 'days_1'
    END = 'end_subscribe'
