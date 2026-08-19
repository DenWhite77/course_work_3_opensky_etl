import sqlite3

import pytest

from src.db_manager import DBManager


@pytest.fixture
def db_manager():
    """Создаёт DBManager с предварительно созданными таблицами."""
    # Создаём базу в памяти и таблицы
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS countries (
            country_id INTEGER PRIMARY KEY AUTOINCREMENT,
            country_name TEXT NOT NULL UNIQUE,
            latitude REAL,
            longitude REAL
        );
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS aeroplanes (
            aeroplane_id INTEGER PRIMARY KEY AUTOINCREMENT,
            icao24 TEXT NOT NULL,
            country_id INTEGER,
            callsign TEXT,
            origin_country TEXT,
            latitude REAL,
            longitude REAL,
            altitude REAL,
            speed REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (country_id) REFERENCES countries(country_id) ON DELETE SET NULL
        );
    """)
    conn.commit()

    # Создаём DBManager, который будет использовать эту базу
    db = DBManager(dbname=":memory:")
    # Подменяем его метод _connect, чтобы возвращал наше соединение
    db._connect = lambda: conn
    return db


def test_insert_country(db_manager):
    """Проверяем вставку страны."""
    db_manager.insert_country("Testland", 10.0, 20.0)
    with db_manager._connect() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT country_name, latitude, longitude FROM countries 
            WHERE country_name='Testland';
        """)
        row = cursor.fetchone()
        assert row is not None
        assert row[0] == "Testland"
        assert row[1] == 10.0
        assert row[2] == 20.0


def test_get_country_map(db_manager):
    """Проверяем получение словаря стран."""
    db_manager.insert_country("Testland1", 10.0, 20.0)
    db_manager.insert_country("Testland2", 30.0, 40.0)
    country_map = db_manager.get_country_map()
    assert "Testland1" in country_map
    assert "Testland2" in country_map
    assert isinstance(country_map["Testland1"], int)


def test_insert_aeroplanes(db_manager):
    """Проверяем вставку самолётов."""
    db_manager.insert_country("Testland", 10.0, 20.0)
    country_id = db_manager.get_country_map()["Testland"]

    aeroplanes_data = [
        {
            "icao24": "TEST123",
            "callsign": "TESTFLIGHT",
            "origin_country": "Testland",
            "latitude": 50.0,
            "longitude": 60.0,
            "altitude": 10000,
            "speed": 500,
            "country_id": country_id,
        }
    ]
    db_manager.insert_aeroplanes(aeroplanes_data)

    with db_manager._connect() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT icao24, callsign FROM aeroplanes WHERE icao24='TEST123';"
        )
        row = cursor.fetchone()
        assert row is not None
        assert row[0] == "TEST123"
        assert row[1] == "TESTFLIGHT"
