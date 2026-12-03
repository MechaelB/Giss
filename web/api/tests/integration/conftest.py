"""Интеграционные тесты: требуют docker (PostgreSQL + PostGIS).

Запуск только в docker: `docker compose -f web/deploy/compose.test.yml up --build api-tests`.
Локально без docker эти тесты пропускаются, если не задан GISS_INTEGRATION=1.
"""

import os

import pytest

_ENABLED = os.environ.get("GISS_INTEGRATION") == "1"


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    skip_marker = pytest.mark.skip(
        reason="интеграционный тест: требует docker (GISS_INTEGRATION=1)"
    )
    for item in items:
        if "tests/integration" in str(item.path).replace("\\", "/"):
            item.add_marker(pytest.mark.docker)
            if not _ENABLED:
                item.add_marker(skip_marker)
