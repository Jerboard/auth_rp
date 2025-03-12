from enum import Enum


# Команды меню
class MenuCommand(str, Enum):
    START = 'start'
    PAY = 'pay'
    SUB = 'sub'


# Команды меню
class UserStatus(str, Enum):
    NEW = 'new'
    SUBSCRIBER = 'subscriber'
    UNSUBSCRIBED = 'unsubscribed'


# Типы тарифов
class TariffType(str, Enum):
    PRIVATE = 'private'
    CORPORATE = 'corporate'


# Ключи к автосообщениям
class Key(str, Enum):
    END_SUB = 'end_sub'


# Ключи планировщика
class SchedulerId(str, Enum):
    CHECK_SUB = 'check_sub'


# Ключи к напоминаниям о конце подписки
class NoticeKey(str, Enum):
    DAYS_5 = 'days_5'
    DAYS_3 = 'days_3'
    DAYS_1 = 'days_1'
    END = 'end_subscribe'
