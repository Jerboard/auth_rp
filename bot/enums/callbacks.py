from enum import Enum


# калбеки
class CB(str, Enum):
    CHECK_SUBSCRIBE = 'check_subscribe'
    SELECT_PLUGIN = 'select_plugin'
    CREATE_PAY_URL = 'create_pay_url'
