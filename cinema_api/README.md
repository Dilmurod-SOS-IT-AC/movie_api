# Кинотеатр

Сайт и API кинотеатра: фильмы, сеансы, покупка и возврат билетов, управление для админа.
FastAPI, SQLAlchemy, PostgreSQL, Alembic, JWT, HTML/CSS/JS без сборки.

Установка на сервер с доменом и Cloudflare: [DEPLOY.md](../DEPLOY.md).

## Запуск в Docker

Нужен Docker с Compose. В папке `cinema_api`:

```
cp .env.example .env
```

Заполнить в `.env` две строки, `DB_PASSWORD` и `SECRET_KEY`, затем:

```
docker compose up -d --build
```

Сайт: http://127.0.0.1:8000, документация API: http://127.0.0.1:8000/docs

## Запуск без Docker

1. В pgAdmin создать базу `cinema_db`.
2. Скопировать `.env.example` в `.env`, вписать пароль от postgres и `SECRET_KEY` (не короче 32 символов).
3. В папке `cinema_api`:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements-dev.txt
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

Если PowerShell не даёт активировать venv: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## Сделать пользователя админом

Сначала зарегистрироваться на сайте, потом:

```
docker compose exec api python -m app.make_admin admin@cinema.uz
```

Без Docker: `python -m app.make_admin admin@cinema.uz`

## Тесты

```
python -m pytest -v
```

`tests/smoke.py` проверяет запущенный Docker на настоящем PostgreSQL. Он создаёт тестовые данные,
поэтому не запускайте его на рабочем сайте. GitHub Actions запускает обе проверки при каждом push.

## Где что лежит

| Папка | Что внутри |
| --- | --- |
| app/routers | адреса API |
| app/services | правила: кто и что может купить, вернуть, удалить |
| app/repositories | запросы к базе |
| app/static | сайт |
| alembic/versions | миграции |
