from datetime import datetime, timedelta

import logging

from gcp_web.settings import scheduler, DEBUG
from tg_bot.messages import send_notice_tg
from .models import Subscription, User
from enums import NoticeKey, UserStatus, Key


logger = logging.getLogger(__name__)


# создаём уведомления для каждого напоминания
def create_notifications(user_id: int, payment_id: int, end_date: datetime):  # не удалять end_date
    # end_date = datetime.now() + timedelta(minutes=6)
    days_map = (5, 3, 1, 0)
    counter = 0
    for key in NoticeKey:
        run_time = end_date - timedelta(days=days_map[counter])
        # run_time = end_date - timedelta(minutes=days_map[counter])
        # logger.warning(f'>> {run_time}')
        counter += 1

        scheduler.add_job(
            func=send_notice_tg,
            trigger='date',
            run_date=run_time,
            id=f"{user_id}-{key}",
            args=[user_id, key, payment_id],
            replace_existing=True,
        )


# создаём уведомления для каждого напоминания
def scheduler_end_subscribe(subscribe_id: int, end_date: datetime):
    end_date = datetime.now()
    run_time = end_date + timedelta(minutes=10)

    scheduler.add_job(
        func=end_subscribe,
        trigger='date',
        run_date=run_time,
        id=f"{subscribe_id}-{Key.END_SUB.value}",
        args=[subscribe_id,],
        replace_existing=True,
    )


# завершает подписку
def end_subscribe(subscribe_id: int):
    now = datetime.now()
    # получаем подписку
    subscribe = Subscription.get_sub_by_id(subscribe_id)
    # если время подписки прошло
    if subscribe and subscribe.end_sub_time < now:
        # удаляем подписку
        subscribe.delete()

        # меняем статус пользователя
        user = User.get_by_hash(subscribe.user_hash)
        user.status = UserStatus.UNSUBSCRIBED.value
        user.save()


# все задачи при отладке
def list_scheduled_jobs():
    if DEBUG:
        jobs = scheduler.get_jobs()
        if not jobs:
            logger.warning("🔹 Нет запланированных задач")
        else:
            logger.warning(f"🔹 Запланированные задачи {len(jobs)}:")
            for job in jobs:
                logger.warning(job)
                # print(f"ID: {job.id}, Next run: {job.next_run_time}, Func: {job.func_ref}")
