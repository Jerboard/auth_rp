import requests
import pytest
import logging
import os
import json
import random
from faker import Faker
from django.urls import reverse
from datetime import datetime

# from payment.models import UserEmail

fake = Faker()


# from gcp_web.settings import USER_BEARER, ADMIN_BEARER

# BASE_URL = "http://127.0.0.1:8000/api/v1/"  # Замени на актуальный адрес сервера
BASE_URL = "http://195.133.73.38/api/v1/"  # Замени на актуальный адрес сервера
USER_BEARER = 'cce1dcdce555082a98274a09d7bd6276e73e96c58faf340838eb3d77a9ff1bfe'
ADMIN_BEARER = 'e60b2eaf25f957bd409d7a24aca0c060aabbe1dc12dceb8c4dd8e982f71de770'


# 1️⃣ Тест для получения настроек плагина (GET-запрос)
# @pytest.mark.django_db
def test_get_config_success():
    headers = {"Authorization": f"Bearer {USER_BEARER}"}
    url = BASE_URL + 'get-config/'

    params = {
        'projectId': fake.random_int(min=1, max=1000),
        'projectDomains': [fake.domain_name(), fake.domain_name()],
        'userId': fake.random_int(min=1, max=10000),
        'userEmail': fake.email(),
        'bindHash': fake.sha256()[:16],
    }

    response = requests.get(url, params=params, headers=headers)

    if response.status_code == 200:
        data = response.json()
        for k, v in data.items():
            if type(v) == dict:
                print(k)
                for k1, v1 in v.items():
                    print(f'    {k1}: {v1}')
            else:
                print(f'{k}: {v}')
    else:
        print(response.status_code)
        print(response.text)


def load_or_generate_emails():
    EMAIL_POOL_FILE = "email_pool.json"
    EMAIL_POOL_SIZE = 20
    if os.path.exists(EMAIL_POOL_FILE):
        with open(EMAIL_POOL_FILE, "r") as f:
            return json.load(f)
    else:
        email_pool = [fake.email() for _ in range(EMAIL_POOL_SIZE)]
        with open(EMAIL_POOL_FILE, "w") as f:
            json.dump(email_pool, f)
        return email_pool


def test_get_config_success_stress():
    email_pool = load_or_generate_emails()
    headers = {"Authorization": f"Bearer {USER_BEARER}"}
    url = BASE_URL + 'get-config/'

    total_requests = 1000
    success_with_user = 0
    success_without_user = 0
    error_requests = 0

    st = datetime.now()

    for i in range(total_requests):
        choice = fake.random_int(1, 3)
        # choice = 3
        try:
            if choice == 1:
                params = {
                    'projectId': fake.random_int(min=1, max=1000),
                    'projectDomains': [fake.domain_name(), fake.domain_name()],
                    'userId': fake.random_int(min=1, max=10000),
                    'userEmail': random.choice(email_pool),
                    'bindHash': fake.sha256()[:16],
                }
                expected_type = "user"
            elif choice == 2:
                params = {
                    'projectId': fake.random_int(min=1, max=1000),
                    'projectDomains': [fake.domain_name(), fake.domain_name()],
                }
                expected_type = "anon"
            else:
                params = {
                    'projetId': fake.random_int(min=1, max=1000),  # 👈 ошибка в ключе
                    'projectDomains': [fake.domain_name(), fake.domain_name()],
                    'userId': fake.random_int(min=1, max=10000),
                    'userEmail': random.choice(email_pool),
                    'bindHash': fake.sha256()[:16],
                }
                expected_type = "error"

            response = requests.get(url, params=params, headers=headers)

            if response.status_code == 200 and expected_type == "user":
                success_with_user += 1
            elif response.status_code == 200 and expected_type == "anon":
                success_without_user += 1
            else:
                error_requests += 1

        except Exception as e:
            print(f'❌ Error on request {i}: {e}')
            error_requests += 1

    elapsed = datetime.now() - st
    print("\n📊 Тест завершён")
    print(f"⏱ Общее время: {elapsed}")
    print(f"📦 Всего запросов: {total_requests}")
    print(f"✅ Успешных с пользователем: {success_with_user}")
    print(f"✅ Успешных без пользователя: {success_without_user}")
    print(f"❌ С ошибкой: {error_requests}")

'''
📊 Тест завершён
⏱ Общее время: 0:03:03.602263
📦 Всего запросов: 1000
✅ Успешных с пользователем: 0
✅ Успешных без пользователя: 0
❌ С ошибкой: 1000

⏱ Общее время: 0:02:30.389711
📦 Всего запросов: 1000
✅ Успешных с пользователем: 330
✅ Успешных без пользователя: 312
❌ С ошибкой: 358
'''


# 2️⃣ Тест для создания нового плагина (POST-запрос)
def test_new_plugin():
    headers = {"Authorization": f"Bearer {ADMIN_BEARER}"}

    data = {
        "pluginId": fake.random_int(1, 99999999),
        "name": fake.text(max_nb_chars=30),
        "isActive": True,
        # "baseSettings": {"foo3": "bar3"},
        "baseSettings": fake.json(),
        "tariffs": [
            {'name': fake.text(max_nb_chars=10), 'price': fake.random_int(100, 10000), 'is_corporate': fake.boolean()},
            {'name': fake.text(max_nb_chars=10), 'price': fake.random_int(100, 10000), 'is_corporate': fake.boolean()},
            # {'name': fake.text(max_nb_chars=10), 'price': fake.text(100), 'is_corporate': fake.boolean()},
            {'name': fake.text(max_nb_chars=10), 'price': fake.random_int(100, 10000), 'is_corporate': fake.boolean()},
        ]
    }
    response = requests.post(f"{BASE_URL}add-plugin/", json=data, headers=headers)

    assert response.status_code == 201, f"Ошибка: {response.text}"
    print("✅ test_new_plugin: OK", response.json())


# 3️⃣ Тест для обновления плагина (POST-запрос)
def test_update_plugin():
    headers = {"Authorization": f"Bearer {USER_BEARER}"}

    data = {
        "projectId": fake.random_int(1, 1000),
        # "pluginId": fake.random_int(1, 1),
        "pluginId": 65657575,
        # "user_hash": "f577gffe3dd",
        "settings": fake.json()
    }
    response = requests.post(f"{BASE_URL}update-plugin/", json=data, headers=headers)

    assert response.status_code == 200, f"Ошибка: {response.text}"
    print("✅ test_update_plugin: OK", response.json())


# 4️⃣ Тест для добавления пользователя с подписками (POST-запрос)
def test_add_user():
    headers = {"Authorization": f"Bearer {ADMIN_BEARER}"}

    data = {
        "userEmail": fake.email(),
        "userHash": fake.sha256()[:16],
        # "tgId": fake.random_int(10000000, 99999999999),
        "plugins": [
            {
                "pluginId": 65657575,
                "endDate": fake.date_time_between_dates(datetime_start=datetime.now()).strftime("%Y-%m-%dT%H:%M:%SZ")
            },
            {
                "pluginId": 68573811,
                "endDate": fake.date_time_between_dates(datetime_start=datetime.now()).strftime("%Y-%m-%dT%H:%M:%SZ")

            },

        ]
    }

    # data = {
    #     "userEmail": 'test@test.ru',
    #     "userHash": '545454fgfffgfg',
    #     # "tgId": fake.random_int(10000000, 99999999999),
    #     "plugins": [
    #         {
    #             # "pluginId": 65657575,
    #             "pluginId": 63733351,
    #             "endDate": '2025-04-25T14:30:00Z'
    #         },
    #     ]
    # }
    response = requests.post(f"{BASE_URL}add-user/", json=data, headers=headers)

    assert response.status_code == 201, f"Ошибка: {response.text}"
    print("✅ test_add_user: OK", response.json())


'''
  ADD_USER: {
    DATA: {
      userEmail: 'test@test.ru',
      userHash: '545454fngfgfg',
      plugins: [{ pluginId: '65657575', endDate: '2025-04-25T14:30:00Z' }],
    },
    URL: 'http://195.133.73.38/api/v1/add-user/',
'''

# ✅ Запускаем тесты вручную
if __name__ == "__main__":
    test_get_config_success_stress()
    # test_get_config_success()
    # test_new_plugin()
    # test_update_plugin()
    # test_add_user()
