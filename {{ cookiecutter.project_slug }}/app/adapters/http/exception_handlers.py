from __future__ import annotations

from typing import TYPE_CHECKING

from fastapi.responses import JSONResponse
from starlette import status

if TYPE_CHECKING:
    from fastapi import Request

    from errors import NotFoundError


async def handle_not_found(_: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(
        {"status": "error", "message": exc.msg},
        status_code=status.HTTP_404_NOT_FOUND,
    )
