from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import models
from app.schemas import schemas
from app.db.database import get_db
from app.api.dependencies import verify_api_key

router = APIRouter()


@router.get("/buildings", response_model=List[schemas.Building])
async def get_buildings(
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список всех зданий"""
    result = await db.execute(select(models.Building))
    buildings = result.scalars().all()
    return buildings
