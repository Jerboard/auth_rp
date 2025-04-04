import requests

# from gcp_web.settings import USER_BEARER, ADMIN_BEARER

BASE_URL = "http://127.0.0.1:8000/api/v1/"  # Замени на актуальный адрес сервера
# BASE_URL = "http://195.133.73.38/api/v1/"  # Замени на актуальный адрес сервера
USER_BEARER = 'cce1dcdce555082a98274a09d7bd6276e73e96c58faf340838eb3d77a9ff1bfe'
ADMIN_BEARER = 'e60b2eaf25f957bd409d7a24aca0c060aabbe1dc12dceb8c4dd8e982f71de770'


# 1️⃣ Тест для получения настроек плагина (GET-запрос)
def test_get_setting():
    # params = {"internal_id": '1f', "user_hash": "3e79b8d175fa4df6", "email": "dgs1df@mail.ru"}
    params = {"internal_id": '1f', "email": "dgs1df@mail.ru"}
    headers = {"Authorization": f"Bearer {USER_BEARER}"}
    response = requests.get(f"{BASE_URL}get-setting/", params=params, headers=headers)

    assert response.status_code == 200, f"Ошибка: {response.text}"
    print("✅ test_get_setting: OK", response.json())


# 2️⃣ Тест для создания нового плагина (POST-запрос)
def test_new_plugin():
    headers = {"Authorization": f"Bearer {ADMIN_BEARER}"}

    data = {
        "internal_id": 'plugin_997',
        "name": "Мой плагин 998",
        "description": "Описание",
        "is_active": True,
        "base_settings": {"foo3": "bar3"}
    }
    response = requests.post(f"{BASE_URL}new-plugin/", json=data, headers=headers)

    assert response.status_code == 201, f"Ошибка: {response.text}"
    print("✅ test_new_plugin: OK", response.json())


# 3️⃣ Тест для обновления плагина (POST-запрос)
def test_update_plugin():
    headers = {"Authorization": f"Bearer {USER_BEARER}"}

    data = {
        "internal_id": '1f',
        "project_id": '1f',
        # "user_hash": "f577gffe3dd",
        "settings": {"foo": "updated_value2", "foo1": "updated_value3"}
    }
    response = requests.post(f"{BASE_URL}update-plugin/", json=data, headers=headers)

    assert response.status_code == 200, f"Ошибка: {response.text}"
    print("✅ test_update_plugin: OK", response.json())


# 4️⃣ Тест для добавления пользователя с подписками (POST-запрос)
def test_add_user():
    headers = {"Authorization": f"Bearer {ADMIN_BEARER}"}

    data = {
        "email": "dgs1df@mail.ru",
        "user_hash": "fffffdddf1",
        "plugins": [
            {
                "internal_id": '1f',
                "end_date": "2025-04-10T14:30:00Z"
            },
            {
                "internal_id": '2f',
                "end_date": "2025-04-10T14:30:00Z"
            },
        ]
    }
    response = requests.post(f"{BASE_URL}add-user/", json=data, headers=headers)

    assert response.status_code == 201, f"Ошибка: {response.text}"
    print("✅ test_add_user: OK", response.json())


# ✅ Запускаем тесты вручную
if __name__ == "__main__":
    test_get_setting()
    test_new_plugin()
    test_update_plugin()
    test_add_user()
