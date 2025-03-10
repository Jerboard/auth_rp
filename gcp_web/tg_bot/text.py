from enums import NoticeKey


texts_dict = {
    NoticeKey.DAYS_5.value: 'До окончания срока подписки осталось 5 дней',
    NoticeKey.DAYS_3.value: 'До окончания срока подписки осталось 3 дня',
    NoticeKey.DAYS_1.value: 'До окончания срока подписки осталось 1 день',
    NoticeKey.END.value: 'Подписка закончена, чтоб пользоваться бла-бла-бла',
    'send_success_payment_tg': 'Оплата успешна, срок окончания подписки {end_time}'
}
