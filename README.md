# 🛩️ Курсовая работа №3: ETL-пайплайн для мониторинга самолётов (OpenSky API)

[![Run tests](https://github.com/DenWhite77/course_work_3_opensky_etl/actions/workflows/ci.yml/badge.svg)](https://github.com/DenWhite77/course_work_3_opensky_etl/actions/workflows/ci.yml)


## 📌 Описание проекта
Данный проект представляет собой ETL-систему, которая:
1. Получает данные о текущем воздушном движении через **OpenSky API**.
2. Загружает информацию о странах через **Nominatim API**.
3. Сохраняет полученные данные в базу данных **SQLite**.
4. Предоставляет аналитику через класс `DBManager`.

## 🗄️ Структура базы данных
- **Таблица `countries`**: хранит информацию о странах (название, координаты).
- **Таблица `aeroplanes`**: содержит данные о самолётах (позывной, скорость, координаты, высота
- и связь с таблицей `countries`).

## 🛠️ Используемый стек
| Компонент | Технология |
| :--- | :--- |
| **Язык** | Python 3.10+ |
| **HTTP-запросы** | `requests` |
| **База данных** | SQLite, `psycopg2-binary` |
| **Тестирование** | `pytest`, `pytest-cov` |
| **Качество кода** | `flake8`, `isort` |
| **Управление зависимостями** | `requirements.txt` / `pyproject.toml` |

## 🚀 Быстрый старт

### 1. Клонировать репозиторий

git clone git@github.com:DenWhite77/course_work_3_opensky_etl.git
cd course_work_3_opensky_etl

### 2. Создать и активировать виртуальное окружение

python -m venv venv
source venv/bin/activate  # для Windows: venv\Scripts\activate

### 3. Установить зависимости

pip install -r requirements.txt

### 4. Настроить .env

Проект по умолчанию использует SQLite (project.db). 
Для работы с PostgreSQL можно указать параметры в .env:


DB_HOST=localhost
DB_PORT=5432
DB_NAME=your_db_name
DB_USER=your_username
DB_PASSWORD=your_password

### 5. Создать таблицы в БД

При первом запуске main.py таблицы создадутся автоматически.
Если хочешь создать их вручную: python src/db_creator.py

### 6. Запустить ETL-процесс

python main.py

### 7. Запуск тестов

pytest -v
pytest --cov=src --cov-report=term

## Автор

Денис Белов
GitHub: DenWhite77
