# AuthCraft — система аутентификации и ролевого доступа (FastAPI)

**AuthCraft** — это лёгкий, но продуманный backend для аутентификации и управления доступом на основе ролей.
В проекте реализованы собственные сессии (JTI + таблица `sessions`), гибкая RBAC-модель и аккуратная архитектура, близкая к боевым проектам.

## Особенности

* FastAPI + SQLAlchemy 2.0 (async) + Alembic
* JWT-аутентификация с хранением JTI в БД
* Сессии с учётом User-Agent и IP
* RBAC: роли → бизнес-элементы → правила доступа (`read|create|update|delete`)
* Сиды с дефолтными ролями (admin/user) и примером бизнес-элемента `products`
* Docker/Poetry окружение, миграции, базовые тесты

## Модель данных

* `users` — пользователи (мягкая деактивация через `is_active=false`)
* `roles` — роли (`admin`, `user`, …)
* `user_roles` — связи многие-ко-многим
* `business_elements` — сущности предметной области (например, `products`)
* `access_roles_rules` — правила доступа по роли и элементу
* `sessions` — сохранение access/refresh JTI с контекстом клиента

## API (основные эндпоинты)

**Auth**

* `POST /auth/register` — регистрация
* `POST /auth/login` — вход (access + refresh)
* `POST /auth/refresh` — обновление access токена
* `POST /auth/logout` — выход (чистка сессий)
* `GET /auth/me` — профиль
* `PATCH /auth/me` — обновить профиль
* `DELETE /auth/me` — деактивировать аккаунт

**Админка**

* `POST/GET /admin/roles` — управление ролями
* `POST/GET /admin/elements` — бизнес-элементы
* `POST/GET /admin/rules` — правила доступа
* `POST /admin/assign-role/{user_id}/{role_id}` — назначение роли

**Пример бизнеса**

* `GET /store/products` — чтение (нужны права `products:read`)
* `POST /store/products` — создание (`products:create`)
* `DELETE /store/products/{id}` — удаление (`products:delete_all`)

## Быстрый старт (Docker)

```bash
cp .env.example .env
docker compose up -d --build
docker compose exec api alembic upgrade head
docker compose exec api make seed
```

Swagger: [http://localhost:8000/docs](http://localhost:8000/docs)
Логин по умолчанию: `admin@example.com` / `admin123`

## Локальный запуск (SQLite, без Docker)

```bash
pip install poetry==1.8.3
poetry install
export DATABASE_URL="sqlite+aiosqlite:///./dev.db"
alembic upgrade head
python -m app.seed
poetry run uvicorn app.main:app --reload
```

## Советы для продакшена

* хранить `SECRET_KEY` в менеджере секретов
* использовать Redis для отзыва токенов
* добавить логирование, метрики, rate-limit на `/auth/login`
* продумать стратегию мульти-сессий или строгую привязку refresh токена
