# Тестовое задание для компании FinansY

Ссылка на задание: [посмотреть](https://docs.google.com/document/d/1TfwfS_y-rXd2__zoT_LaA-tSsrZ7t4pdTXzRoYn3AFU/edit?usp=drive_link)

<details><summary>Задание</summary>

**Стек**: Python + FastAPI + SQLite + Docker

**Задача**:  Создать веб-сервис для сокращения URL-адресов (аналог bit.ly).

**Функционал**:
* Сокращение ссылки --  Эндпоинт: POST /api/v1/shorten. Принимает URL, возвращает короткую ссылку с уникальным кодом.
* Редирект -- Эндпоинт: GET /s/{code}.  Выполняет редирект на оригинальный URL и увеличивает счётчик переходов.
* Статистика -- Эндпоинт: GET /api/v1/stats/{code}. Возвращает оригинальный URL, количество переходов и дату создания

**Требования**
* FastAPI — с автоматической документацией (Swagger — /docs).
* SQLite — хранение ссылок и счётчика переходов.
* Валидация URL — возвращать 400 при неверном формате.
* Уникальный 6-символьный код ([a-zA-Z0-9]).
* Docker — образ на основе python: 3.11, запуск через docker-compose up.
* requirements.txt — зависимости.
</details>

## Разворачивание и запуск проекта

Перед началом необходимо создать `.env` в корне проекта. С возможным содержимым можно ознакомиться 
с помощью файла `.env.example`. Заполнение `.env` опционально. Настройки по умолчанию пригодны 
для успешного тестирования функциональности.

Для удобного билда и запуска можно воспользоваться данной командой

```shell
  docker compose up --build
```

После успешного билда и запуска проект готов. Можете перейти по
Swagger: `/docs`.

> Создание БД и применение миграций автомаетическое, ничего руками делать не нужно

## Интеграция слоёв (поток запросов)

1. `POST /api/v1/shorten`:
   - Валидация входного URL (`utils.urls.validate_http_url`).
   - Получение `uow` и `repo` через DI.
   - `url_repo.create_with_unique_code` создаёт запись (генерация кода в `utils.codegen`).
   - `ShortLinkService.make(...)` формирует короткий URL по реальному маршруту.
   - Ответ: `{ code, short_url }`.

2. `GET /s/{code}`:
   - `redirects.py` ищет запись, делает `UPDATE clicks = clicks + 1` (атомарно), отдаёт `307`.

3. `GET /api/v1/stats/{code}`:
   - Возвращает `{ original_url, clicks, created_at }`.

4. Транзакции контролирует `core.uow.AsyncUnitOfWork`. Репозитории не коммитят.

## Замечания по безопасности и устойчивости

- Редирект — `307 Temporary Redirect` (не кэшируется навсегда).
- Ограничение схемы URL — только `http/https`.
- Проверка CRLF в заголовке `Location`.
- Инкремент кликов — атомарный `clicks = clicks + 1` на стороне БД.
- Для SQLite под нагрузкой:
  - режим WAL;
  - увеличенный `timeout` соединения;

## Структура папок

## Корень приложения

### `app/main.py`
- Создаёт экземпляр `FastAPI`, подключает роутеры.
- Применяет миграции в случае заданного параметра `AUTO_MIGRATE`
- Ничего «бизнесового» не делает — только сборка приложения.

### Системное ядро

#### `app/core/config.py`
- Конфигурация проекта через `pydantic-settings`:
  - `PROJECT_NAME`, `PROJECT_VERSION`, `API_V1_STR`.
  - Параметры БД: `SQLALCHEMY_DATABASE_URI` (async, `sqlite+aiosqlite:///…`).
  - Параметры формирования коротких ссылок:  
    `PUBLIC_BASE_URL` (если хотите жёстко задать домен),  
    `FORCE_HTTPS` (принудительная схема https).  
- Читает значения из `.env`.

#### `app/core/migrations.py`
- Ищет файл alembic.
- Если есть новая версия непримененной миграции, применяет её

### Доступ к данным (ORM)

#### `app/db/base.py`
- Базовый `DeclarativeBase` для моделей SQLAlchemy.

#### `app/db/db.py`
- Инициализация async-движка SQLAlchemy и фабрики сессий:
  - `create_async_engine(...)`, `async_sessionmaker(..., expire_on_commit=False)`.
- Экспортирует `AsyncSessionMaker` (или `get_db()` — если используется прямая DI без UoW).

#### `app/db/uow.py`
- Реализация Unit of Work для управления транзакцией на запрос:
  - В `__aenter__` создаёт `AsyncSession` и начинает транзакцию.
  - В `__aexit__` делает `commit()` или `rollback()` и закрывает сессию.
  - `repo(cls)` — фабрика репозиториев на текущей сессии.
- Позволяет держать бизнес-операции атомарными без `commit` внутри репозитория.

#### `app/db/models/url_map.py`
- Модель таблицы сокращённых ссылок:
  - `id: int` (PK).
  - `code: str(6)` — уникальный код, индекс, `UNIQUE`.
  - `original_url: str(2048)` — исходная ссылка.
  - `clicks: int` — счётчик кликов.
  - `created_at: datetime` — время создания (server default).
- Важно: типы аннотированы python-типами (`datetime` и т. д.), а не типами SQLAlchemy.

### Репозитории

#### `app/repositories/base.py`
- Общая базовая реализация репозитория (generic):
  - Хранит ссылку на `model` и `session`.
  - Предоставляет заготовки для CRUD по необходимости.
- Не делает `commit/rollback` — это обязанность UoW.

#### `app/repositories/url_repo.py`
- Специализированный репозиторий для `URLMap`:
  - `get_by_code(code)` — получить запись по коду.
  - `create_with_unique_code(original_url, code_len=6, max_attempts=10)` — вставка с попытками генерации кода. Оборачивает `flush()` в `begin_nested()` и ретраит при `IntegrityError`, чтобы избежать падения на `commit`.
  - `increment_clicks_and_get(code)` — атомарный инкремент `clicks = clicks + 1` через UPDATE на стороне БД. По необходимости синхронизирует in-memory объект через `synchronize_session="fetch"` или `refresh(item)`.

### Утилиты

#### `app/utils/codegen.py`
- Генерация 6-символьного кода из `[a-zA-Z0-9]` через `secrets.choice`.

#### `app/utils/urls.py`
- Единая точка валидации/нормализации URL c Pydantic v2:
  - `HTTP_URL = TypeAdapter(HttpUrl)` — переиспользуемый адаптер.
  - `parse_http_url(value) -> HttpUrl` — доменная валидация, кидает `ValidationError`.
  - `validate_http_url(value) -> HttpUrl` — веб-обёртка: при ошибке возвращает `HTTP 400`.
  - `normalize_url_str(value) -> str` — канонизированная строка для сохранения в БД.
  - `try_parse_http_url(value) -> Optional[HttpUrl]` — мягкая проверка без исключений.

#### `app/utils/short_link.py`
- `ShortLinkService` — генерация короткой ссылки на основе реального маршрута:
  - По умолчанию использует именованный маршрут `redirect_code_root` (`/{code}`); если отсутствует — fallback на `redirect_code` (`/s/{code}`).
  - Строит абсолютный URL через `request.url_for(...)` с учётом `host`, `root_path`, прокси.
  - Опционально принудительно переводит схему в `https` (`force_https=True`).
- Важно именовать маршруты редиректов:
  - `name="redirect_code"` для `/s/{code}`.


