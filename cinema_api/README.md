# Кинотеатр API — стартовый проект

Готово (пройдено раньше): настройки и .env, подключение к PostgreSQL, модели,
Pydantic-схемы, роутеры фильмов, сеансов и билетов.

Пустые файлы с пометкой «ШАГ N / TODO» заполняем на уроке, по порядку.

## 0. Подготовка (уже знаем)

1. pgAdmin 4 → Servers → PostgreSQL → правый клик Databases → Create → Database…
   Имя: `cinema_db`, Owner: `postgres` → Save.
2. В `.env` вписать свой пароль от postgres (`DB_PASSWORD=...`).
3. Терминал в папке проекта:
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Если PowerShell не даёт активировать venv:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## План урока

| Шаг | Файл | Тема |
| --- | --- | --- |
| 1 | app/exceptions.py | Собственные исключения |
| 2 | app/security.py | Хеширование паролей, JWT |
| 3 | app/repositories/ | Репозиторий (ООП) |
| 4 | app/services/ | Сервисный слой |
| 5 | app/dependencies.py | Текущий пользователь, роли |
| 6 | app/routers/auth.py | Регистрация и вход |
| 7 | app/main.py | Подключить исключения и auth |
| 8 | alembic/ | Миграции: создать таблицы |
| 9 | tests/ | Тесты pytest |

Сервер запустится только после шага 7 (роутеры уже ссылаются на сервисы),
а таблицы появятся после шага 8.

## Запуск после шага 8
```
python -m uvicorn app.main:app --reload
```
http://127.0.0.1:8000/docs

## Сделать пользователя админом (pgAdmin → Query Tool)
```sql
UPDATE users SET role = 'admin' WHERE email = 'admin@cinema.uz';
```

## Тесты (после шага 9)
```
python -m pytest -v
```
