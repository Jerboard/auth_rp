import os

from zoneinfo import ZoneInfo


class Config:
    debug = bool(int(os.getenv('DEBUG')))

    if debug:
        token = os.getenv("TEST_TOKEN")
        channel_id = int(os.getenv('CHANNEL_ID_TEST'))
        channel_link = os.getenv('CHANNEL_LINK_TEST')
        # prodamus_notice_url = os.getenv('PRODAMUS_NOTICE_URL_TEST')
        prodamus_notice_url = os.getenv('PRODAMUS_NOTICE_URL')
        return_url = os.getenv('BOT_LINK_TEST')
    else:
        token = os.getenv("TEST_TOKEN")
        channel_id = int(os.getenv('CHANNEL_ID_TEST'))
        channel_link = os.getenv('CHANNEL_LINK_TEST')
        # token = os.getenv("TOKEN")
        # channel_id = int(os.getenv('CHANNEL_ID'))
        # channel_link = os.getenv('CHANNEL_LINK')
        # prodamus_notice_url = os.getenv('PRODAMUS_NOTICE_URL')
        prodamus_notice_url = 'http://195.133.73.38/payment/'
        return_url = os.getenv('BOT_LINK')

    db_host = os.getenv('DB_HOST')
    db_port = os.getenv('DB_PORT')
    db_name = os.getenv('POSTGRES_DB')
    db_user = os.getenv('POSTGRES_USER')
    db_password = os.getenv('POSTGRES_PASSWORD')
    db_url = f'postgresql+asyncpg://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'

    redis_host = os.getenv('REDIS_HOST')
    redis_port = os.getenv('REDIS_PORT')

    tz = ZoneInfo('Europe/Moscow')

    prodamus_url = os.getenv('PRODAMUS_URL')
    prodamus_success_url = os.getenv('PRODAMUS_SUCCESS_URL')
    # prodamus_shop_id = int(os.getenv('PRODAMUS_SHOP_ID'))
    prodamus_secret_key = os.getenv('PRODAMUS_KEY')

    date_format = '%d.%m.%Y'
    time_format = '%H:%M'
    datetime_format = '%H:%M %d.%m.%Y'


conf = Config()
