import logging

from src.api_client import NominatimClient, OpenSkyClient
from src.db_manager import DBManager

logger = logging.getLogger(__name__)


def load_countries(db_manager: DBManager, countries: list):
    """Загружает список стран с координатами в БД."""
    nom_client = NominatimClient()

    for country_name in countries:
        coords = nom_client.get_country_coordinates(country_name)
        if coords:
            db_manager.insert_country(country_name, coords["lat"], coords["lon"])
        else:
            logger.warning(f"Страна {country_name} не загружена.")


def load_aeroplanes(db_manager: DBManager):
    """Загружает данные о самолетах из OpenSky API в БД."""
    logger.info("Загрузка данных о самолетах...")

    # 1. Получаем данные из OpenSky API
    opensky_client = OpenSkyClient()
    states = opensky_client.get_states()

    if not states:
        logger.warning("Нет данных от OpenSky API.")
        return

    # 2. Получаем словарь соответствия стран и их ID из БД
    country_map = db_manager.get_country_map()

    # 3. Подготавливаем данные для вставки
    aeroplanes_data = []
    for state in states:
        # Проверяем, что страна происхождения есть и известна
        origin_country = state[2] if len(state) > 2 and state[2] else None
        if origin_country and origin_country in country_map:
            country_id = country_map[origin_country]
        else:
            country_id = None  # Если страна не найдена, оставляем NULL

        # Формируем словарь с данными самолета
        aeroplane = {
            "icao24": state[0] if len(state) > 0 else None,
            "callsign": state[1].strip() if len(state) > 1 and state[1] else None,
            "origin_country": origin_country,
            "latitude": state[6] if len(state) > 6 else None,
            "longitude": state[5] if len(state) > 5 else None,
            "altitude": state[7] if len(state) > 7 else None,
            "speed": state[9] if len(state) > 9 else None,
            "country_id": country_id,
        }
        aeroplanes_data.append(aeroplane)

    logger.info(f"Подготовлено {len(aeroplanes_data)} записей о самолетах.")

    # 4. Загружаем данные в БД
    if aeroplanes_data:
        db_manager.insert_aeroplanes(aeroplanes_data)
        logger.info(f"Загружено {len(aeroplanes_data)} записей о самолетах.")
    else:
        logger.warning("Нет данных для загрузки.")
