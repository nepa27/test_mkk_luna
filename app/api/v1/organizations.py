import math
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import models
from app.schemas import schemas
from app.db.database import get_db
from app.api.dependencies import verify_api_key

router = APIRouter()


@router.get("/organizations/by-building/{building_id}", response_model=List[schemas.Organization])
async def get_organizations_by_building(
        building_id: int,
        db: AsyncSession = Depends(get_db),
        api_key: str = Depends(verify_api_key)
):
    """Получить все организации в конкретном здании"""
    result = await db.execute(
        select(models.Organization)
        .filter(models.Organization.building_id == building_id)
        .options(selectinload(models.Organization.building))
        .options(selectinload(models.Organization.activities))
    )
    orgs = result.scalars().all()
    return orgs


@router.get("/organizations/by-activity/{activity_id}", response_model=List[schemas.Organization])
async def get_organizations_by_activity(
        activity_id: int,
        db: AsyncSession = Depends(get_db),
        api_key: str = Depends(verify_api_key)
):
    """Получить все организации по виду деятельности (включая вложенные)"""
    result = await db.execute(
        select(models.Activity).filter(models.Activity.id == activity_id)
    )
    activity = result.scalar_one_or_none()

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    activity_ids = [activity_id]

    async def get_child_ids(parent_id):
        result = await db.execute(
            select(models.Activity).filter(models.Activity.parent_id == parent_id)
        )
        children = result.scalars().all()
        for child in children:
            activity_ids.append(child.id)
            await get_child_ids(child.id)

    await get_child_ids(activity_id)

    result = await db.execute(
        select(models.Organization)
        .join(models.organization_activity)
        .filter(models.organization_activity.c.activity_id.in_(activity_ids))
        .options(selectinload(models.Organization.building))
        .options(selectinload(models.Organization.activities))
        .distinct()
    )
    orgs = result.scalars().all()
    return orgs


@router.get("/organizations/by-location", response_model=List[schemas.Organization])
async def get_organizations_by_location(
        latitude: float,
        longitude: float,
        radius: Optional[float] = None,
        min_lat: Optional[float] = None,
        max_lat: Optional[float] = None,
        min_lon: Optional[float] = None,
        max_lon: Optional[float] = None,
        db: AsyncSession = Depends(get_db),
        api_key: str = Depends(verify_api_key)
):
    """Получить организации в радиусе или прямоугольной области"""
    result = await db.execute(select(models.Building))
    buildings = result.scalars().all()

    if radius:
        filtered_buildings = []
        for building in buildings:
            distance = math.sqrt(
                (building.latitude - latitude) ** 2 + (building.longitude - longitude) ** 2
            ) * 111
            if distance <= radius:
                filtered_buildings.append(building.id)
    elif all([min_lat, max_lat, min_lon, max_lon]):
        filtered_buildings = [
            b.id for b in buildings
            if min_lat <= b.latitude <= max_lat and min_lon <= b.longitude <= max_lon
        ]
    else:
        raise HTTPException(status_code=400, detail="Provide either radius or rectangle coordinates")

    result = await db.execute(
        select(models.Organization)
        .filter(models.Organization.building_id.in_(filtered_buildings))
        .options(selectinload(models.Organization.building))
        .options(selectinload(models.Organization.activities))
    )
    orgs = result.scalars().all()
    return orgs


@router.get("/organizations/{organization_id}", response_model=schemas.OrganizationWithPhones)
async def get_organization(
        organization_id: int,
        db: AsyncSession = Depends(get_db),
        api_key: str = Depends(verify_api_key)
):
    """Получить информацию об организации по ID с телефонами"""
    result = await db.execute(
        select(models.Organization)
        .filter(models.Organization.id == organization_id)
        .options(selectinload(models.Organization.building))
        .options(selectinload(models.Organization.activities))
    )
    org = result.scalar_one_or_none()

    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    result = await db.execute(
        select(models.organization_phone.c.phone)
        .filter(models.organization_phone.c.organization_id == organization_id)
    )
    phones = [row[0] for row in result.all()]

    org_dict = {
        "id": org.id,
        "name": org.name,
        "building_id": org.building_id,
        "building": org.building,
        "activities": org.activities,
        "phones": phones
    }

    return org_dict


@router.get("/organizations/search/by-name", response_model=List[schemas.Organization])
async def search_organizations_by_name(
        name: str,
        db: AsyncSession = Depends(get_db),
        api_key: str = Depends(verify_api_key)
):
    """Поиск организаций по названию"""
    result = await db.execute(
        select(models.Organization)
        .filter(models.Organization.name.ilike(f"%{name}%"))
        .options(selectinload(models.Organization.building))
        .options(selectinload(models.Organization.activities))
    )
    orgs = result.scalars().all()
    return orgs
