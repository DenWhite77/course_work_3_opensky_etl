import sqlite3

import pytest

from src.db_manager import DBManager


@pytest.fixture
def db():
    """Создаёт временную базу данных с таблицами для тестов."""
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
    return conn


def test_simple_table_exists(db):
    """Проверяем, что таблица countries существует."""
    cursor = db.cursor()
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='countries'"
    )
    assert cursor.fetchone() is not None
