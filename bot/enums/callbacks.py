from enum import Enum


# калбеки
class CB(str, Enum):
    CHECK_SUBSCRIBE = 'check_subscribe'
    SELECT_PLUGIN = 'select_plugin'
    SELECT_DURATION = 'select_duration'
    CREATE_PAY_URL = 'create_pay_url'
    EDIT_USER_DATA = 'edit_user_data'
