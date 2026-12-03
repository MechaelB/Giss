# ARCH: Giss веб   (ТЗ 1.2, ТУ 1.0)   Статус: утверждено

## 1. Компоненты
```mermaid
flowchart LR
  B[Браузер: React + MapLibre] -->|HTTPS 443| C[Caddy]
  C -->|/| UI[ui: статика Vite]
  C -->|/api, /tiles| A[api: FastAPI + uvicorn]
  A --> P[(PostgreSQL 16 + PostGIS)]
  A --> F[/том files/]
  A --> T[/том tiles: *.pmtiles + кэш онлайн-тайлов/]
  A -. онлайн-режим .-> O[внешние подложки]
```
- **Один backend-процесс** (uvicorn, 2 воркера). Фоновых очередей нет: PDF и Excel формируются синхронно (для 2000 объектов это быстро).
- **Срез грунта рисует backend** (Python → SVG, модуль `section/render.py`). Тот же SVG показывает UI и вставляет в PDF, поэтому изображение везде одинаковое.
- **Пересчёт координат на backend** (pyproj). UI вызывает `/coords/transform`, но точка всегда хранится в WGS84.

## 2. Структура репозитория
```
web/api/
  pyproject.toml            # fastapi, uvicorn, sqlalchemy[asyncio]2, asyncpg, alembic, geoalchemy2, pyproj,
                            # argon2-cffi, python-multipart, weasyprint, openpyxl, simplekml?, httpx, pytest
  Dockerfile
  alembic/ + alembic.ini
  giss/
    main.py                 # app factory, роутеры, обработчики ошибок
    config.py               # Settings из env (pydantic-settings)
    db.py                   # engine, session dependency
    security.py             # argon2, сессии, CSRF, зависимости require_role(...)
    audit.py                # write_audit(), write_changes()
    models/                 # SQLAlchemy-модели (по файлу на область)
    schemas/                # Pydantic-схемы запросов и ответов
    routers/                # auth, users, dict, objects, works, files, section, coords, revisions, exports, settings, tiles, audit
    services/               # бизнес-логика без HTTP: current_values, revisions, section_validate, coords, ...
    section/render.py       # SVG разреза
    exports/                # pdf.py (WeasyPrint + jinja2 шаблон), xlsx.py, geo.py (GeoJSON/KML)
    cli.py                  # `giss create-admin`, `giss seed`
    seed/                   # начальные справочники (JSON)
  tests/
    unit/                   # без БД: coords, current_values, section validate/render, revisions — запускаются локально
    integration/            # с БД (PostGIS) — запускаются в docker compose -f compose.test.yml
web/ui/
  package.json              # react 18, typescript, vite, maplibre-gl, pmtiles, echarts, @tanstack/react-query, react-router
  src/
    api/                    # типизированный клиент (fetch + CSRF)
    pages/                  # Login, ChangePassword, MapPage, Admin/*, RevisionsPlan, Archive
    components/map, passport/*, forms/*, coords/*
  e2e/                      # Playwright
web/deploy/
  docker-compose.yml        # db, api, ui(сборка → caddy), caddy
  compose.test.yml          # db-test + api-tests + e2e
  Caddyfile, .env.example, backup.sh, restore.sh, make-offline-map.sh
docs/                       # README, architecture, api, setup, CHANGELOG
```

## 3. Схема БД
```mermaid
erDiagram
  users ||--o{ sessions : ""
  object_types ||--o{ objects : ""
  object_types ||--o{ field_defs : "поля паспорта"
  object_types ||--o{ object_type_parameters : ""
  parameters ||--o{ object_type_parameters : ""
  work_types ||--o{ field_defs : "поля записи"
  work_types ||--o{ work_type_parameters : ""
  parameters ||--o{ work_type_parameters : ""
  objects ||--o{ objects : "parent (водозабор)"
  objects ||--o{ work_records : ""
  objects ||--o{ measurements : ""
  work_records ||--o{ measurements : ""
  parameters ||--o{ measurements : ""
  objects ||--o{ attachments : ""
  work_records ||--o{ attachments : ""
  file_types ||--o{ attachments : ""
  objects ||--o{ section_layers : ""
  rocks ||--o{ section_layers : ""
  objects ||--o{ construction_elements : ""
  work_records ||--o{ construction_elements : ""
  objects ||--o{ change_log : ""
```

### Таблицы (кратко; все `id bigserial`, время `timestamptz`, служебные `created_at/by`, `updated_at/by`)
| Таблица | Поля | Заметки |
|---|---|---|
| `users` | login (уник., citext), full_name, role (`viewer`/`engineer`/`admin`), password_hash, must_change_password, is_blocked, failed_attempts, locked_until | не удаляются |
| `sessions` | token_hash (sha256), user_id, csrf_token, created_at, last_seen_at, expires_at, ip, user_agent | idle 12 ч; cookie хранит токен, в БД только хэш |
| `object_types` | code, name, icon, revision_period_days, has_section, sort, is_hidden | сид: production_well, observation_well, spring, intake |
| `parameters` | code, name, unit, decimals, is_hidden | замеряемые: debit (л/с), static_level (м), dynamic_level (м), pH, … |
| `object_type_parameters` | object_type_id, parameter_id, sort | какие параметры видны в паспорте типа |
| `work_types` | code, name, is_revision, sort, is_hidden | сид: revision(is_revision), repair, pumping_gis, lab_analysis |
| `work_type_parameters` | work_type_id, parameter_id, sort | какие замеры вводятся в записи |
| `field_defs` | owner_kind (`object_type`/`work_type`), owner_id, code, name, data_type (`text`/`number`/`date`/`enum`/`bool`), unit, options jsonb, required, sort, is_hidden | уник. (owner_kind, owner_id, code); удаление запрещено, если есть данные → только hide |
| `objects` | type_id, number, name, cadastral_number (индекс, не уник.), status (`planned`/`active`/`repair`/`conserved`/`liquidated`), geom geometry(Point,4326) GIST, region, district, locality, street, plot, customer, notes, parent_id, attributes jsonb, commissioned_on date, revision_period_days_override, is_archived, archived_at/by, version int | `attributes` — значения field_defs типа по code |
| `work_records` | object_id, work_type_id, performed_on date, performers, description, attributes jsonb, is_deleted, deleted_at/by | правка автором ≤ 24 ч (ФТ-20) |
| `measurements` | object_id, parameter_id, value numeric, measured_on date, work_record_id null, is_deleted | work_record_id null — значение, введённое при создании/правке паспорта |
| `attachments` | object_id, work_record_id null, file_type_id, original_name, stored_name (uuid), mime, size, sha256, supersedes_id null, is_deleted, uploaded_at/by | новая версия того же типа: supersedes_id → предыдущий |
| `file_types` | code, name, sort, is_hidden | сид: 7 графиков прототипа + act, lab_protocol, photo, other, section_file |
| `rocks` | code, name, color, pattern, sort, is_hidden | pattern — id штриховки из `section/patterns.py` |
| `section_layers` | object_id, depth_from, depth_to, rock_id null, description, is_aquifer, aquifer_name, age_index, no_data bool | заменяются целиком (PUT), изменения → change_log |
| `construction_elements` | object_id, kind (`casing`/`filter`/`cementation`/`pump`/`sump`), depth_from, depth_to, diameter_mm, params jsonb, valid_from date, valid_to date null, work_record_id null | текущая конструкция: valid_to is null; при замене старые элементы получают valid_to |
| `change_log` | object_id, entity, entity_id, field, old jsonb, new jsonb, user_id, at | вкладка «Журнал изменений» |
| `audit_log` | at, user_id null, action, entity, entity_id, details jsonb, ip | ФТ-19 |
| `crs` | name, kind (`wgs84_dd`/`wgs84_dms`/`utm`/`sk42_gk`/`custom`), epsg null, proj null, towgs84 null, zone_mode (`auto`/`manual`), is_builtin, is_default, sort | сид 4 встроенных |
| `settings` | key, value jsonb | `map` (mode, basemaps[], offline_file, overlays), `revision_warn_days` (30) |

### Ключевые правила (services/)
- **Текущее значение параметра** = последний неудалённый `measurement` по (`measured_on` desc, `id` desc). Реализуется SQL-представлением `v_current_values (object_id, parameter_id, value, measured_on, work_record_id)` через `DISTINCT ON`. Денормализации нет, поэтому пересчитывать после удаления записи (ФТ-20) не нужно.
- **Следующая ревизия** = max(`performed_on` записей с `work_types.is_revision`, иначе `commissioned_on`, иначе `created_at::date`) + coalesce(override, type.revision_period_days). Статус: `overdue` / `soon` (≤ warn_days) / `ok` / `none` (период не задан). Считается SQL-представлением `v_revision_status`.
- **Оптимистическая блокировка:** `PATCH /objects/{id}` требует `version`; при несовпадении 409 с телом `{current, changes_since}`.
- **Атомарность (НФТ-06):** запрос = одна транзакция. Файл сначала пишется во временный путь и переименовывается после коммита, при откате удаляется.
- **Проверка слоёв:** отсортированы по `depth_from`, первый начинается с 0, нет пересечений, разрывы допускаются только через слой `no_data`. Конструкция не глубже забоя (max depth_to слоёв или `attributes.depth`). Ошибки возвращаются списком `{index, field, code, message}`.

## 4. API (`/api/v1`, JSON; ошибки `{detail, code, errors?}`)
Аутентификация: cookie `giss_session` (HttpOnly, Secure, SameSite=Lax). Для POST/PUT/PATCH/DELETE нужен заголовок `X-CSRF-Token` (значение отдаёт `/auth/me`). Роль проверяется зависимостью на каждом роутере.

| Метод и путь | Роль | Назначение | ФТ |
|---|---|---|---|
| POST /auth/login, POST /auth/logout, GET /auth/me, POST /auth/change-password | все | вход; блок 5/15 мин; must_change_password → 403 `password_change_required` на всё, кроме me/change-password/logout | 01 |
| GET/POST /users, PATCH /users/{id}, POST /users/{id}/reset-password | admin | управление пользователями | 02 |
| GET /dict | все | все справочники одним ответом (кэш UI) | 17 |
| CRUD /dict/{object-types,parameters,work-types,file-types,rocks,crs,fields} | admin | справочники; DELETE → 409, если есть данные (предложить hide) | 17, 22 |
| GET /objects/map?filters | все | лёгкий GeoJSON: id, type, status, number, cadastral, revision_status | 03, 11 |
| GET /objects?filters&q&page&size&sort | все | список для панели | 11 |
| POST /objects | engineer+ | создание; дубль кадастра → 409 `cadastral_duplicate`, повтор с `confirm_duplicate=true` | 05 |
| GET /objects/{id} | все | паспорт: поля, attributes, current_values, revision, children | 06 |
| PATCH /objects/{id} | engineer+ | правка с version → change_log | 07, 12 |
| POST /objects/{id}/archive, /restore; GET /objects/archived | admin | архив | 18 |
| GET /objects/{id}/changes | все | журнал изменений | 06 |
| GET/POST /objects/{id}/works; PATCH/DELETE /works/{id} | все / engineer+ | записи о работах + measurements + construction_change | 08, 20 |
| GET /objects/{id}/series?parameter_id&from&to | все | точки для графика динамики | 10 |
| GET /objects/{id}/files; POST (multipart); GET /files/{id}?inline; DELETE /files/{id} | все / engineer+ | файлы, ≤ 50 МБ, magic-проверка | 09 |
| GET/PUT /objects/{id}/section/layers | все / engineer+ | литология | 21 |
| GET/PUT /objects/{id}/section/construction?at=date | все / engineer+ | конструкция; PUT с work_record_id закрывает старые элементы | 21 |
| GET /objects/{id}/section.svg?at=date, .png | все | рисунок разреза | 21 |
| POST /coords/transform {crs_id, x, y, zone?} → {wgs84:{lat,lon}, views:[{crs_id,text}]}; GET /coords/views?lat&lon | все | пересчёт | 22 |
| GET /revisions/plan?days; GET /revisions/plan.xlsx | все | план ревизий | 13 |
| GET /objects/{id}/passport.pdf?from&to | все | паспорт PDF | 14 |
| GET /export/registry.xlsx?filters; /export/objects.geojson; /export/objects.kml | все | выгрузки | 15, 16 |
| GET /settings/map; PUT /settings/map; GET /settings/map/offline-files | все / admin | режим карты, список .pmtiles в томе tiles | 04 |
| GET /tiles/online/{source}/{z}/{x}/{y} | все | кэш-прокси (только URL из settings; в офлайн-режиме 404) | 04 |
| GET /tiles/offline/{file}.pmtiles (Range-запросы) | все | отдача PMTiles | 04 |
| GET /audit?user&object&from&to | admin | журнал действий | 19 |
| GET /health | — | healthcheck | ТУ |

Фильтры (общие для map/list/export): `type_id[]`, `status[]`, `revision_status[]`, `q` (number/name/cadastral/customer/locality, ILIKE), `near=lat,lon,radius_m`, `include_liquidated`.

## 5. UI
- **MapPage:** слева панель (поиск, фильтры, список с виртуализацией), справа карта MapLibre: слой-кластер из `/objects/map`, значки по типу, цвет по статусу, кольцо по revision_status. Переключатель подложек. Кнопка «Добавить объект» (engineer+).
- **Паспорт** — выезжающая справа панель (на телефоне полноэкранная) с вкладками: Данные, Срез грунта (SVG с backend + редактор слоёв и конструкции таблицами), Графики и файлы, История работ, Динамика (ECharts), Журнал.
- **Формы** строятся по `field_defs` и `parameters` из `/dict`.
- **Ввод координат:** выбор CRS → поля (DD, или Г/М/С, или X/Y + зона) → предпросмотр точки на карте.
- **Admin:** пользователи, справочники (включая породы с предпросмотром штриховки и CRS), настройки карты, журнал действий, архив.

## 6. Решения (ADR кратко)
- ADR-1: PostgreSQL + PostGIS, а не MS SQL: бесплатно, геофункции, нет лимита Express.
- ADR-2: серверные сессии в БД вместо JWT: можно отзывать (блокировка пользователя действует сразу).
- ADR-3: SVG разреза строит backend: один рисунок для UI и PDF.
- ADR-4: динамические поля в `jsonb` по `field_defs` (ФТ-17); замеряемые величины в отдельной таблице `measurements`, а не в jsonb, ради истории и графиков.
- ADR-5: офлайн-карта — PMTiles, отдаётся самим api по Range-запросам, без отдельного тайл-сервера.
- ADR-6: интеграционные тесты только в docker (`compose.test.yml`), локально — unit без БД.
