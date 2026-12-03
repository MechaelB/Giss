"""Асинхронный движок и сессия БД.

Движок создаётся лазily при первом обращении, поэтому импорт модуля без БД не падает.
Один запрос = одна транзакция: commit при успехе, rollback при исключении.
"""

from collections.abc import AsyncIterator
from functools import lru_cache

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from giss.config import get_settings


@lru_cache
def get_engine() -> AsyncEngine:
    return create_async_engine(get_settings().database_url, pool_pre_ping=True)


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(get_engine(), expire_on_commit=False)


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI-зависимость: сессия с транзакцией на весь запрос."""
    factory = get_session_factory()
    async with factory() as session, session.begin():
        yield session
