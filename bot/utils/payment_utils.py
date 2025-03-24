import hashlib
import logging
import urllib  # добавил
import json  # добавил
import hmac  # добавил
from collections.abc import MutableMapping  # добавил
from datetime import datetime
from typing import Optional, Dict, Any
from urllib.parse import quote


logger = logging.getLogger(__name__)


class ProdamusPayment:
    def __init__(
            self,
            prodamus_url: str,
            prodamus_secret_key: str,
            prodamus_return_url: str,
            prodamus_success_url: str,
            prodamus_notice_url: str,
            duration: int,
            tariff_id: int,
            tariff_name: str,
            amount: int,
    ):
        self.prodamus_url = prodamus_url
        self.secret_key = prodamus_secret_key
        self.prodamus_return_url = prodamus_return_url
        self.prodamus_success_url = prodamus_success_url
        self.prodamus_notice_url = prodamus_notice_url
        self.tariff_id = tariff_id
        self.tariff_name = tariff_name
        self.amount = amount
        self.duration = duration

    # обновлённая сигнатура
    def _generate_signature(self, data: Dict[str, Any]) -> str:

        # переводим все значения data в string c помощью кастомной функции deep_int_to_string (см ниже)
        self.deep_int_to_string(data)

        # переводим data в JSON, с сортировкой ключей в алфавитном порядке, без пробелом и экранируем бэкслеши
        data_json = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(',', ':')).replace("/", "\\/")

        # создаем подпись с помощью библиотеки hmac и возвращаем ее
        return hmac.new(self.secret_key.encode('utf8'), data_json.encode('utf8'), hashlib.sha256).hexdigest()

    def deep_int_to_string(self, dictionary: dict):
        for key, value in dictionary.items():
            if isinstance(value, MutableMapping):
                self.deep_int_to_string(value)
            elif isinstance(value, list) or isinstance(value, tuple):
                for k, v in enumerate(value):
                    self.deep_int_to_string({str(k): v})
            else:
                dictionary[key] = str(value)

    def _prepare_payment_data(self, user_id: int) -> Dict[str, Any]:
        """Подготовка данных для оплаты"""
        order_id = f"{int(datetime.now().timestamp())}_{user_id}"

        success_payload = f'?user={user_id}&order={order_id}&tariff={self.tariff_id}&duration={self.duration}'
        logger.warning(f'>>>> {self.prodamus_notice_url + success_payload}')

        # Базовые данные и товары
        data = {
            'order_id': order_id,
            'customer_extra': "Текст, который отобразится в поле 'Дополнительные данные'",
            'do': 'pay',
            'sys': 'niktarion',
            "urlReturn": self.prodamus_return_url,
            "urlSuccess": self.prodamus_success_url,  # возвращаем на страницу магазина
            # "urlSuccess": self.prodamus_success_url + success_payload,
            "urlNotification": self.prodamus_notice_url + success_payload,
            # "urlNotification": notice_url,
            'products': [
                {
                    'name': self.tariff_name,
                    'price': self.amount,
                    'quantity': '1',
                },
            ],
        }

        # Создаём словарь без вложенных структур
        flattened_data = {key: value for key, value in data.items() if not isinstance(value, list)}

        # Добавляем вложенные структуры с индексированием
        flattened_data.update({
            f'products[{i}][{key}]': value
            for i, product in enumerate(data.get("products", []))
            for key, value in product.items()
        })

        # Добавляем подпись
        flattened_data['signature'] = self._generate_signature(data)

        return flattened_data

    def _generate_url(self, data: Dict[str, Any]) -> str:

        query_string = urllib.parse.urlencode(data, doseq=True)
        return f"{self.prodamus_url}payment/form?{query_string}"

    def create_payment_link(
            self,
            user_id: int,
    ) -> Optional[str]:
        """Создание ссылки на оплату"""
        try:
            # Подготовка данных
            data = self._prepare_payment_data(user_id)

            # Генерация URL
            url = self._generate_url(data)

            return url

        except Exception as e:
            logger.warning(e)
            return None

    def verify_callback(self, data: Dict[str, Any]) -> bool:
        """Проверка подписи колбэка"""
        try:
            if 'signature' not in data:
                return False

            received_signature = data.pop('signature')
            calculated_signature = self._generate_signature(data)

            if calculated_signature != received_signature:
                return False

            return True

        except Exception as e:
            logger.warning(e)
            return False


"""
Тестовые карты Сбербанка: 

МИР
Номер карты 2202 2050 0001 2424
Дата истечения срока действия 05/35
Проверочный код на обратной стороне 669

MasterCard
Номер карты 5469 9801 0004 8525
Дата истечения срока действия 05/26
Проверочный код на обратной стороне 041
Проверочный код 3-D Secure 111111

Visa
Номер карты 4006 8009 0096 2514
Дата истечения срока действия 05/26
Проверочный код на обратной стороне 941
Проверочный код 3-D Secure 111111
"""
