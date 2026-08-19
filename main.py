import os
import logging
from dotenv import load_dotenv
from src.db_manager import DBManager
from src.etl_pipeline import load_countries, load_aeroplanes

# Загружаем переменные окружения из файла .env
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Основная функция запуска."""
    logger.info("Запуск ETL-пайплайна...")

    # Создаём менеджер для подключения к БД (SQLite)
    db_manager = DBManager(dbname='project.db')

    # Список стран для загрузки
    countries = ['Russia', 'United States', 'Germany', 'France', 'Canada', 'China']

    # Загружаем страны в БД
    load_countries(db_manager, countries)
    logger.info("Загрузка стран завершена.")

    # TODO: Следующий шаг — загрузка самолётов из OpenSky API
    load_aeroplanes(db_manager)

if __name__ == "__main__":
    main()
