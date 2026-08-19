"""
Модуль db_creator.py

Отвечает за создание таблиц countries и aeroplanes в базе данных PostgreSQL.
Использует переменные окружения из файла .env для подключения к БД.
"""

import os

import psycopg2
from dotenv import load_dotenv

# Загружаем переменные окружения из файла .env
load_dotenv()


def get_connection():
    """Создаёт и возвращает подключение к базе данных PostgreSQL."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )


def create_tables():
    """Создаёт таблицы countries и aeroplanes, если они ещё не существуют."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Создание таблицы countries
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS countries (
                country_id SERIAL PRIMARY KEY,
                country_name VARCHAR(100) NOT NULL UNIQUE,
                country_code VARCHAR(10),
                latitude DECIMAL(9, 6),
                longitude DECIMAL(9, 6)
            );
        """)
        print("✅ Таблица 'countries' создана (или уже существует).")

        # Создание таблицы aeroplanes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS aeroplanes (
                aeroplane_id SERIAL PRIMARY KEY,
                icao24 VARCHAR(20) NOT NULL,
                country_id INTEGER REFERENCES countries(country_id) ON DELETE SET NULL,
                callsign VARCHAR(50),
                origin_country VARCHAR(100),
                latitude DECIMAL(9, 6),
                longitude DECIMAL(9, 6),
                altitude DECIMAL(10, 2),
                speed DECIMAL(10, 2),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        print("✅ Таблица 'aeroplanes' создана (или уже существует).")

        conn.commit()
        print("\n✅ Все таблицы успешно созданы!")

    except psycopg2.Error as e:
        print(f"❌ Ошибка при работе с базой данных: {e}")
        if conn:
            conn.rollback()
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


if __name__ == "__main__":
    create_tables()
