"""Прикладные исключения. Превращаются в ответ формата {detail, code, errors?}."""

from typing import Any


class AppError(Exception):
    """Ошибка с HTTP-статусом и машиночитаемым кодом."""

    def __init__(
        self,
        status_code: int,
        code: str,
        detail: str,
        errors: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.code = code
        self.detail = detail
        self.errors = errors
