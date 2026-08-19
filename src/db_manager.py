import logging
import sqlite3

logger = logging.getLogger(__name__)


class DBManager:
    def __init__(self, dbname: str = "project.db"):
        """Инициализация с SQLite (файл в корне проекта)."""
        self.db_path = dbname
        self._create_tables_if_not_exists()  # <-- Это должно быть здесь!
        logger.info(f"DBManager инициализирован с SQLite: {dbname}")

    def _connect(self):
        """Создаёт и возвращает новое подключение к SQLite."""
        return sqlite3.connect(self.db_path)

    def _create_tables_if_not_exists(self):
        """Создаёт таблицы, если они ещё не существуют."""
        with self._connect() as conn:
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
            logger.info("Таблицы созданы или уже существуют.")

    def insert_country(self, country_name: str, lat: float, lon: float) -> None:
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO countries (country_name, latitude, longitude)
                VALUES (?, ?, ?)
                ON CONFLICT (country_name) DO NOTHING;
            """,
                (country_name, lat, lon),
            )
            conn.commit()
            logger.info(f"Страна '{country_name}' добавлена или уже существует.")

    def get_country_map(self) -> dict:
        """Возвращает словарь {country_name: country_id} из таблицы countries."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT country_name, country_id FROM countries;")
            return {row[0]: row[1] for row in cursor.fetchall()}

    def insert_aeroplanes(self, aeroplanes_data: list) -> None:
        """Вставляет список самолётов в таблицу aeroplanes."""
        if not aeroplanes_data:
            return
        with self._connect() as conn:
            cursor = conn.cursor()
            for aero in aeroplanes_data:
                cursor.execute(
                    """
                    INSERT INTO aeroplanes (
                        icao24, callsign, origin_country, latitude, longitude, 
                        altitude, speed, country_id
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                    (
                        aero["icao24"],
                        aero["callsign"],
                        aero["origin_country"],
                        aero["latitude"],
                        aero["longitude"],
                        aero["altitude"],
                        aero["speed"],
                        aero["country_id"],
                    ),
                )
            conn.commit()
            logger.info(f"Загружено {len(aeroplanes_data)} записей о самолётах.")

    def get_countries_and_aeroplanes_count(self) -> list:
        """Получает список всех стран и количество самолетов в их воздушных пространствах."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.country_name, COUNT(a.aeroplane_id) as aeroplane_count
                FROM countries c
                LEFT JOIN aeroplanes a ON c.country_id = a.country_id
                GROUP BY c.country_name
                ORDER BY aeroplane_count DESC;
            """)
            rows = cursor.fetchall()
            return [{"country_name": row[0], "aeroplane_count": row[1]} for row in rows]

    def get_all_aeroplanes(self) -> list:
        """Получает список всех воздушных судов."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT aeroplane_id, icao24, callsign, origin_country, 
                       latitude, longitude, altitude, speed, timestamp
                FROM aeroplanes
                ORDER BY timestamp DESC;
            """)
            rows = cursor.fetchall()
            return [
                {
                    "aeroplane_id": row[0],
                    "icao24": row[1],
                    "callsign": row[2],
                    "origin_country": row[3],
                    "latitude": row[4],
                    "longitude": row[5],
                    "altitude": row[6],
                    "speed": row[7],
                    "timestamp": row[8],
                }
                for row in rows
            ]

    def get_avg_speed(self) -> float:
        """Получает среднюю скорость по самолетам."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT AVG(speed) FROM aeroplanes WHERE speed IS NOT NULL;")
            result = cursor.fetchone()[0]
            return float(result) if result else 0.0

    def get_aeroplanes_with_higher_speed(self) -> list:
        """Получает список самолетов со скоростью выше средней."""
        avg_speed = self.get_avg_speed()
        if avg_speed == 0:
            return []
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT icao24, callsign, speed
                FROM aeroplanes
                WHERE speed > ?
                ORDER BY speed DESC;
            """,
                (avg_speed,),
            )
            rows = cursor.fetchall()
            return [
                {"icao24": row[0], "callsign": row[1], "speed": row[2]} for row in rows
            ]

    def get_aeroplanes_with_keyword(self, keyword: str) -> list:
        """Получает список самолетов с ключевым словом в позывном."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT icao24, callsign, origin_country, speed
                FROM aeroplanes
                WHERE callsign LIKE ?
                ORDER BY callsign;
            """,
                (f"%{keyword}%",),
            )
            rows = cursor.fetchall()
            return [
                {
                    "icao24": row[0],
                    "callsign": row[1],
                    "origin_country": row[2],
                    "speed": row[3],
                }
                for row in rows
            ]
