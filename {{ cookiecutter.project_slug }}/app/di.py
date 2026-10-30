from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy.ext.asyncio.engine import AsyncEngine

from services.example_service import ExampleService
{% if cookiecutter.include_db %}
from settings import SETTINGS

from repos.base_pg import BasePgRepo
{% endif %}
if TYPE_CHECKING:
    import inject
    {% if cookiecutter.include_db %}
    from sqlalchemy.ext.asyncio import AsyncEngine
    {% endif %}

{% if cookiecutter.include_db %}
def create_engine() -> AsyncEngine:
    from sqlalchemy import QueuePool
    from sqlalchemy.ext.asyncio import create_async_engine

    engine = create_async_engine(
        url=SETTINGS.postgresql_dsn,
        poolclass=QueuePool,
        pool_size=SETTINGS.PG_POOL_SIZE,
        max_overflow=SETTINGS.PG_POOL_MAX_OVERFLOW,
        pool_pre_ping=SETTINGS.PG_PRE_PING,
        pool_recycle=SETTINGS.PG_POOL_RECYCLE,
        pool_timeout=SETTINGS.PG_POOL_TIMEOUT,
    )
    return engine

def create_base_repo(engine: AsyncEngine) -> BasePgRepo:
    from repos.base_pg import BasePgRepo

    return BasePgRepo(engine=engine)
{% endif %}

def configure(binder: inject.Binder) -> None:
    """Композиционный корень"""
    {% if cookiecutter.include_db %}
    engine = create_engine()
    binder.bind(SETTINGS.DISPOSE_ENGINE_TASK, engine.dispose)

    repo = create_base_repo(engine)
    {% endif %}
    example_service = ExampleService(
        {% if cookiecutter.include_db %}
        repo=repo
        {% endif %}
    )
    binder.bind(
        ExampleService, 
        example_service,
    )
