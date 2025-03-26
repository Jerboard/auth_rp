import requests
import random
from datetime import datetime


def test_payment_request():
    url = "http://127.0.0.1/payment/"
    # url = "http://195.133.73.38//payment/"
    url = 'http://195.133.73.38/payment/'
    data = {
        "date": "2025-03-25T15:49:20+03:00",
        "order_id": random.randint(1000000, 9999999),
        "order_num": f"{int(datetime.now().timestamp())}_524275902",
        "domain": "niktarion.payform.ru",
        "sum": 70001.00,
        "currency": "rub",
        "customer_phone": "+79812344567",
        "customer_email": "jgjfn@mail.ru",
        "customer_extra": "Тест тариф 1 на 10 мес.",
        "payment_type": "Оплата картой, выпущенной в РФ",
        "commission": 3.5,
        "commission_sum": 2450.00,
        "attempt": "1",
        "sys": "niktarion",
        "_param_user": "524275902",
        "_param_tariff": "1",
        "products": [{"name": "Тест тариф 1", "price": "7000.00", "quantity": "10", "sum": "70000.00"}],
        "payment_status": "success",
        "payment_status_description": "Успешная оплата",
        "payment_init": "manual"
    }
    response = requests.post(url, json=data)
    print(response.json())


if __name__ == '__main__':
    test_payment_request()


'''
https://webhook.site/6765be94-4d3f-408a-90c8-88cde43dbab0/api/v1/get-setting/plugin_id:int
https://webhook.site/6765be94-4d3f-408a-90c8-88cde43dbab0/api/v1/get-setting?internal_id=1&user_hash=f577gffe3dd

https://webhook.site/6765be94-4d3f-408a-90c8-88cde43dbab0/api/v1/update-plugin/

https://webhook.site/6765be94-4d3f-408a-90c8-88cde43dbab0/api/v1/new-plugin/

https://webhook.site/6765be94-4d3f-408a-90c8-88cde43dbab0/api/v1/add-user/

'''
# data = {
#     'internal_id': 1,
#     'user_hash': 'f577gffe3dd',
#     'settings': {
#         'foo': 'bar',
#     }
#
# }
#
# data = {
#     'internal_id': 1,
#     'name': 'Текст до 255 символов',
#     'description': 'Текст',
#     'is_active': '1 - если да, 0 - если нет',
#     'settings': {
#         'foo': 'bar',
#     }
# }
#
# data = {
#     'user_hash': 'f577gffe3dd',
#     'plugins': [
#         {
#             'internal_id': 1,
#             'end_date': '2025-03-10T14:30:00Z'
#         }
#     ]
# }
