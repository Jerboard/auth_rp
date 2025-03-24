import requests

from datetime import datetime


def test_request():
    order_id = f"{int(datetime.now().timestamp())}_524275902"
    success_answer = f'http://127.0.0.1:8000/payment?user=524275902&tariff=1&duration=3&_payform_status=success&_payform_id=29768335&_payform_order_id={order_id}&_payform_sign=c5fcdfb042185282b7e6ba960d6564ab00ebab8bb3366d3c54e3ba7ce75e75c6'

    response = requests.get(url=success_answer)
    print(response.status_code)
    if response.status_code <= 204:
        print('Успех!')
        res_json: dict = response.json()
        for k, v in res_json.items():
            print(f'{k}: {v}')

    else:
        print(response.text)


if __name__ == '__main__':
    test_request()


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
