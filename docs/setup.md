# Окружение и запуск
## Docker (основной способ)
```bash
cp web/.env.example web/.env      # заполнить SECRET_KEY, пароль БД
cd web/deploy
docker compose up -d --build
```
## Тесты в Docker
```bash
cd web/deploy
docker compose -f compose.test.yml up --build --abort-on-container-exit
```
## Локально без БД (unit-тесты и сборка UI)
```bash
cd web/api && python -m venv .venv && .venv/Scripts/pip install fastapi pydantic-settings sqlalchemy httpx pytest
.venv/Scripts/python -m pytest tests/unit -q
cd ../ui && npm install && npm run typecheck && npm run build
```
## Переменные окружения (`web/.env`)
`DATABASE_URL`, `SECRET_KEY`, `FILES_DIR`, `TILES_DIR`, `SESSION_IDLE_HOURS` — см. `web/.env.example`.
