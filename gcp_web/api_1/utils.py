from payment.models import Subscription, User, UserEmail, UserGetCourse
from enums import SubType


# проверяем тип подписки
def get_sub_type(user: User, email: str = None, sub: Subscription = None) -> str:
    # проверяем тип подписки
    subscription_type = SubType.FREE.value
    if sub:
        # если подписка корпоративная то оплачена
        if sub.is_corporate:
            subscription_type = SubType.PAID.value

        # если емаил пользователя совпадает с емейлом оплатившего подписку
        elif email:
            paid_user = UserEmail.get_user(sub.paid_email)
            if paid_user == user:
                subscription_type = SubType.PAID.value

    return subscription_type


# обрабатываем пользователя (находим и сохраняем новые данные)
def hand_user(bind_hash: str = None, email: str = None, gc_id: int = None) -> (User, str, list[int]):
    # смотрим по bind_hash
    user = User.get_by_bind_hash(bind_hash) if bind_hash else None

    # ищем, если нет bind_hash
    if not user and email:
        user = UserEmail.get_user(email)

    elif not user and gc_id:
        user = UserGetCourse.get_user(gc_id)

    # создаём, если не нашли
    if not user:
        user = User.add_user()

    # обновляем либо находим почту
    if email:
        UserEmail.add(user=user, email=email)
    else:
        email = UserEmail.get_emil(user)

    if gc_id:
        UserGetCourse.add(user=user, gc_id=gc_id)

    gc_id_list = UserGetCourse.get_user_ids(user)

    return user, email, gc_id_list
