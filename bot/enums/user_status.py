from enum import Enum


# статусы пользователя
class UserStatusFSM(str, Enum):
    PHONE = 'phone'
    EMAIL = 'email'
