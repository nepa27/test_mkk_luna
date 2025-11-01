from typing import List, Optional
from pydantic import BaseModel


class ActivityBase(BaseModel):
    name: str
    parent_id: Optional[int] = None
    level: int = 1


class Activity(ActivityBase):
    id: int

    class Config:
        from_attributes = True


class BuildingBase(BaseModel):
    address: str
    latitude: float
    longitude: float


class Building(BuildingBase):
    id: int

    class Config:
        from_attributes = True


class OrganizationBase(BaseModel):
    name: str
    building_id: int


class Organization(OrganizationBase):
    id: int
    building: Building
    activities: List[Activity] = []

    class Config:
        from_attributes = True


class OrganizationWithPhones(Organization):
    phones: List[str] = []
