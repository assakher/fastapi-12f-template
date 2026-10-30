from __future__ import annotations

from contextlib import asynccontextmanager
from contextvars import ContextVar
from typing import TYPE_CHECKING, Self

from sqlalchemy import TableClause, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase

from errors import AppError

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator
    from uuid import UUID

    from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine


_current_conn: ContextVar[AsyncConnection | None] = ContextVar("_current_conn", default=None)


class BasePgRepo:
    def __init__(self, engine: AsyncEngine) -> None:
        self._engine = engine

    @property
    def _connection(self) -> AsyncConnection | None:
        return _current_conn.get()

    @asynccontextmanager
    async def _map_errors(self) -> AsyncGenerator[None]:
        """Maps internal sqlalchemy error classes into app specific ones"""
        try:
            yield
        except SQLAlchemyError as err:
            raise AppError("CHANGE ME") from err

    @asynccontextmanager
    async def _connect(self) -> AsyncGenerator[AsyncConnection]:
        if self._connection is not None:
            yield self._connection
        else:
            async with (
                self._map_errors(),
                self._engine.connect() as conn,
                conn.begin(),
            ):
                yield conn

    @asynccontextmanager
    async def transaction(self) -> AsyncGenerator[Self]:
        if self._connection is not None:
            yield self
            return

        async with self._map_errors(), self._engine.connect() as conn:
            token = _current_conn.set(conn)
            try:
                async with conn.begin():
                    yield self
            finally:
                _current_conn.reset(token)

    async def get[T: DeclarativeBase](
        self,
        model: type[T],
        key: UUID,
    ) -> T | None:
        stmt = select(model).where(model.__mapper__.primary_key[0] == key)
        async with self._connect() as conn:
            res = await conn.execute(stmt)
        return res.scalar_one_or_none()

    async def add[T: DeclarativeBase](self, instance: T) -> T:
        payload = {col: getattr(instance, col.name) for col in instance.__mapper__.c}
        table: TableClause = instance.__table__  # type: ignore[assignment]
        stmt = insert(table).values(payload).returning(instance.__class__)
        async with self._connect() as conn:
            res = await conn.execute(stmt)
        return res.scalar_one()
