import sqlite3
from unittest.mock import Mock, patch

import pytest

from src.db_manager import DBManager
from src.etl_pipeline import load_aeroplanes, load_countries


@pytest.fixture
def db_manager():
    """Создаёт DBManager с предварительно созданными таблицами."""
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

    db = DBManager(dbname=":memory:")
    db._connect = lambda: conn
    return db


@patch("src.etl_pipeline.NominatimClient")
def test_load_countries(mock_nominatim_client, db_manager):
    """Проверяем, что load_countries правильно обрабатывает список стран."""
    mock_client = Mock()
    mock_client.get_country_coordinates.side_effect = [
        {"lat": 10.0, "lon": 20.0},
        {"lat": 30.0, "lon": 40.0},
    ]
    mock_nominatim_client.return_value = mock_client

    countries = ["Testland1", "Testland2"]
    load_countries(db_manager, countries)

    country_map = db_manager.get_country_map()
    assert "Testland1" in country_map
    assert "Testland2" in country_map


@patch("src.etl_pipeline.OpenSkyClient")
def test_load_aeroplanes(mock_opensky_client, db_manager):
    """Проверяем загрузку самолётов."""
    db_manager.insert_country("Testland", 10.0, 20.0)
    country_id = db_manager.get_country_map()["Testland"]

    mock_client = Mock()
    mock_client.get_states.return_value = [
        ["abc123", "CALLSIGN", "Testland", None, None, 50.0, 60.0, 10000, None, 500]
    ]
    mock_opensky_client.return_value = mock_client

    load_aeroplanes(db_manager)

    with db_manager._connect() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT icao24 FROM aeroplanes WHERE icao24='abc123';")
        row = cursor.fetchone()
        assert row is not None
        assert row[0] == "abc123"
