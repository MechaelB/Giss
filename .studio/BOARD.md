# BOARD Giss   ТЗ 1.3 (утверждено) · ТУ 1.0 · ARCH утверждено
| id | Этап/задача | Роль | ФТ | Статус | Артефакт | Проверено |
|---|---|---|---|---|---|---|
| T0a | Перенос WinForms в legacy/ | оркестратор | — | ✅ (не закоммичено) | legacy/ | git status: 38 rename |
| T1 | Архитектура | оркестратор | все | ✅ утверждено | .studio/ARCH.md | — |
| T0b | Каркас web/ (api, ui, deploy, compose.test) | studio-backend (haiku) | — | ✅ | web/, docs/ | pytest 2 passed, typecheck+build ok |
| T2 | Дизайн-прототип + DESIGN.md + печатная форма | studio-designer | 03–22 | ✅ одобрено | .studio/design/ | jsdom: 30 паспортов × 3 роли × вкладки, формы — 0 ошибок |
| T3 | Backend ядро | studio-backend | 01,02,05,07,12,17,18,19,22 | ⬜ | web/api | — |
| T4 | Backend: работы, файлы, срез, ревизии, тайлы | studio-backend | 04,08,09,10,13,20,21 | ⬜ | web/api | — |
| T5 | Frontend | studio-frontend | 03–13,17–22 | ⬜ | web/ui | — |
| T6 | Экспорт PDF/Excel/Geo | studio-backend | 14,15,16 | ⬜ | web/api/giss/exports | — |
| T7 | Ревью → QA → AppSec → фиксы | review/qa/appsec | все | ⬜ | QA_REPORT, SECURITY_REPORT | — |
| T8 | Деплой-пакет + docs | studio-backend/оркестратор | ТУ | ⬜ → КТ-4 | web/deploy, docs/ | — |
## Решения
- Код пишется здесь, тестирование в Docker у Мыши; локально только unit/typecheck/build.
- Коммиты не делаю без команды Мыши.
## Агенты
.claude/agents/studio-{backend,frontend,designer,qa,appsec}.md
## Открытые проблемы
- T3: SECRET_KEY сделать обязательным (≥ 32 символа, отказ старта) — сейчас Optional в config.py.
- Python 3.12 локально нет (venv на 3.13); проверка на 3.12 — при docker-сборке у Мыши.
- compose.test.yml: e2e-сервис Playwright добавить на этапе QA.
