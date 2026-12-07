# FireStats Map

Веб-приложение для анализа лесных пожаров Республики Саха (Якутия) за 2008–2025 годы.

## Возможности

- Импорт данных из Excel.
- Фильтрация пожаров по годам и районам.
- Интерактивная тепловая карта.
- Анализ количества, площади и причин пожаров.
- REST API для получения статистики.

## Технологии

- Python 3.12
- FastAPI
- Streamlit
- Folium
- SQLite и SQLAlchemy
- Pandas
- Pytest
- Docker и Docker Compose
- GitHub Actions

## Запуск

Для запуска необходим Docker.

Поместите годовые реестры Excel в директорию `data/`.

Соберите Docker-образ:

```bash
docker compose build
```

Импортируйте данные:

```bash
docker compose run --rm dashboard python import_data.py
```

Запустите приложение:

```bash
docker compose up -d
```

- Дашборд: http://localhost:8501
- Swagger UI: http://localhost:8000/docs

Остановка приложения:

```bash
docker compose down
```

## REST API

| Метод | URL | Описание |
|---|---|---|
| GET | `/health` | Проверка состояния API |
| GET | `/fires?year=2008` | Список пожаров |
| GET | `/stats/years` | Статистика по годам |
| GET | `/stats/districts?year=2008` | Статистика по районам |

## Тестирование

```bash
pip install -r requirements.txt
python -m pytest -q
```

## CI/CD

GitHub Actions автоматически запускает тесты, собирает Docker-образ и публикует его в GitHub Container Registry при обновлении ветки `main`.

## Данные

Исходные файлы Excel и локальная база данных не хранятся в репозитории. Тепловая карта отображает плотность зарегистрированных пожаров.
