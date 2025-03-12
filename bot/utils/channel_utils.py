from aiogram.exceptions import TelegramBadRequest
from aiogram.enums.chat_member_status import ChatMemberStatus
from datetime import datetime

from init import bot
from settings import conf, log_error
from db import User


# Проверяет подписку на канал
async def check_subscribe(user_id: int) -> bool:
    try:
        # проверяем подписку
        chat_member = await bot.get_chat_member(chat_id=conf.channel_id, user_id=user_id)

        member_list = [ChatMemberStatus.MEMBER.value, ChatMemberStatus.CREATOR.value, ChatMemberStatus.ADMINISTRATOR.value]
        is_sub = True if chat_member.status in member_list else False
        await User.update(
            user_id=user_id,
            last_check_time=datetime.now(),
            is_sub=is_sub
        )
        return is_sub
        # else:
        #     await User.update(
        #         user_id=user_id,
        #         last_check_time=datetime.now(),
        #         is_sub=False
        #     )
        #     return False

    except TelegramBadRequest as e:
        log_error(e)
        return False
