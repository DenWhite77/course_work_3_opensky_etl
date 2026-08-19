"""
Модуль api_client.py

Отвечает за взаимодействие с OpenSky Network API и Nominatim API.
Использует публичные эндпоинты.
"""

import logging
from typing import Dict, List, Optional

import requests

logger = logging.getLogger(__name__)


class OpenSkyClient:
    BASE_URL = "https://opensky-network.org/api"

    def __init__(self):
        self.session = requests.Session()
        logger.info("OpenSkyClient инициализирован.")

    def get_states(self) -> Optional[List[Dict]]:
        """Получает текущие векторы состояния всех самолётов."""
        url = f"{self.BASE_URL}/states/all"
        try:
            logger.info(f"Выполняется запрос к {url}...")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            states = data.get("states", [])
            logger.info(f"Получено {len(states)} записей.")
            return states
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка при запросе к OpenSky API: {e}")
            return None


class NominatimClient:
    """Клиент для работы с Nominatim API (OpenStreetMap)."""

    BASE_URL = "https://nominatim.openstreetmap.org"

    def __init__(self):
        self.session = requests.Session()
        # Nominatim требует User-Agent для идентификации
        self.session.headers.update(
            {
                "User-Agent": "OpenSkyETLProject/1.0 (Denis Belov; DenisAlexWhite1977@gmail.com)"
            }
        )
        logger.info("NominatimClient инициализирован.")

    def get_country_coordinates(self, country_name: str) -> Optional[Dict]:
        """
        Получает координаты (широта, долгота) страны по её названию.
        Возвращает словарь с 'lat' и 'lon' или None, если страна не найдена.
        """
        params = {"q": country_name, "format": "json", "limit": 1}
        try:
            logger.info(f"Поиск координат для страны: {country_name}")
            response = self.session.get(
                f"{self.BASE_URL}/search", params=params, timeout=10
            )
            response.raise_for_status()
            data = response.json()

            if data:
                result = {"lat": float(data[0]["lat"]), "lon": float(data[0]["lon"])}
                logger.info(f"Координаты для {country_name}: {result}")
                return result
            else:
                logger.warning(f"Страна {country_name} не найдена")
                return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка при запросе к Nominatim API: {e}")
            return None
