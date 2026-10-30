from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/system", tags=["System"])


@router.get("/liveness")
async def liveness() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readiness")
async def readiness() -> dict[str, str]:
    return {"status": "ok"}
