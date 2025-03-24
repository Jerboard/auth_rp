from apscheduler.triggers.interval import IntervalTrigger

from init import scheduler, bot
from settings import log_error
from db import User
from data import texts_dict
from .channel_utils import check_subscribe
from enums import SchedulerId


# запускает планировщики
async def start_schedulers():
    scheduler.add_job(
        func=check_user_sub,
        trigger=IntervalTrigger(minutes=1),
        id=SchedulerId.CHECK_SUB.value,
        replace_existing=True
    )
    scheduler.start()


# тормозит планировщики
async def shutdown_schedulers():
    scheduler.remove_job(job_id=SchedulerId.CHECK_SUB.value)
    scheduler.shutdown()
    log_error('scheduler shutdown', wt=False)


# проверка подписки
async def check_user_sub():
    user = await User.get_for_check_sub()
    # если нет пользователей, ничего не делаем
    if not user:
        return

    # проверка
    is_sub = await check_subscribe(user_id=user.user_id)

    # если отписался отправляем сообщение
    if not is_sub:
        try:
            await bot.send_message(chat_id=user.user_id, text=texts_dict.get('check_user_sub'))
        except Exception as e:
            log_error(e)
