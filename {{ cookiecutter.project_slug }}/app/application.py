from __future__ import annotations

from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

import inject
from fastapi import FastAPI
from prometheus_client import make_asgi_app

import di
from adapters.http.exception_handlers import handle_not_found
from adapters.http.probes import router as probes_router
from errors import NotFoundError
from log import get_logger
from settings import SETTINGS

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator

logger = get_logger()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    logger.info("Starting app")

    inject.configure(di.configure)

    yield
    {%- if cookiecutter.include_db -%}
    
    dispose_engine = inject.instance(SETTINGS.DISPOSE_ENGINE_TASK)
    await dispose_engine()
    {% endif %}

    logger.info("Shutting down")


def application() -> FastAPI:
    app = FastAPI(
        debug=SETTINGS.DEBUG,
        title=SETTINGS.SERVICE_NAME,
        lifespan=lifespan,
        exception_handlers={
            NotFoundError: handle_not_found,
        },
        openapi_url="/openapi.json",
        docs_url="/swagger-ui",
    )

    app.include_router(probes_router)
    app.mount("/metrics", make_asgi_app())  

    return app
