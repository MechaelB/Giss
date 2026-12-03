# Архитектура
Полное описание — `.studio/ARCH.md`. Кратко: Caddy (TLS, статика UI) → FastAPI (`web/api/giss`) → PostgreSQL + PostGIS; файлы и офлайн-карта (.pmtiles) в томах Docker.
Модули api: `routers/` (HTTP), `services/` (логика), `models/` (SQLAlchemy), `section/` (SVG разреза), `exports/` (PDF/Excel/Geo).
