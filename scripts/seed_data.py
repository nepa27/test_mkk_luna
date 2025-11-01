import asyncio
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import insert
from app.db.database import async_session_maker, engine
from app.models import models


async def seed_data():
    """Заполнение БД тестовыми данными"""

    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)

    async with async_session_maker() as db:
        try:
            buildings = [
                models.Building(address="г. Москва, ул. Ленина 1, офис 3", latitude=55.7558, longitude=37.6173),
                models.Building(address="г. Москва, ул. Сталина 1, офис 3", latitude=55.6558, longitude=36.5173),
                models.Building(address="г. Москва, ул. Путина 1, офис 3", latitude=55.6668, longitude=38.6173)
            ]
            db.add_all(buildings)
            await db.commit()

            activities = [
                models.Activity(name="Еда", level=1),
                models.Activity(name="Автомобили", level=1)
            ]
            db.add_all(activities)
            await db.commit()

            from sqlalchemy import select
            result = await db.execute(select(models.Activity).filter(models.Activity.name == "Еда"))
            food_activity = result.scalar_one()

            result = await db.execute(select(models.Activity).filter(models.Activity.name == "Автомобили"))
            auto_activity = result.scalar_one()

            sub_activities = [
                models.Activity(name="Мясная продукция", parent_id=food_activity.id, level=2),
                models.Activity(name="Молочная продукция", parent_id=food_activity.id, level=2),
                models.Activity(name="Грузовые", parent_id=auto_activity.id, level=2),
                models.Activity(name="Легковые", parent_id=auto_activity.id, level=2),
            ]
            db.add_all(sub_activities)
            await db.commit()

            result = await db.execute(select(models.Activity).filter(models.Activity.name == "Мясная продукция"))
            meat = result.scalar_one()

            result = await db.execute(select(models.Activity).filter(models.Activity.name == "Молочная продукция"))
            milk = result.scalar_one()

            result = await db.execute(select(models.Activity).filter(models.Activity.name == "Грузовые"))
            truck = result.scalar_one()

            result = await db.execute(select(models.Activity).filter(models.Activity.name == "Легковые"))
            passenger = result.scalar_one()

            sub_sub_activities = [
                models.Activity(name="Запчасти", parent_id=passenger.id, level=3),
                models.Activity(name="Аксессуары", parent_id=passenger.id, level=3),
            ]
            db.add_all(sub_sub_activities)
            await db.commit()

            org1 = models.Organization(name='ООО "Рога и Копыта"', building_id=buildings[0].id)
            org1.activities = [meat, milk]
            db.add(org1)
            await db.commit()
            await db.refresh(org1)

            await db.execute(
                insert(models.organization_phone).values([
                    {"organization_id": org1.id, "phone": "2-222-222"},
                    {"organization_id": org1.id, "phone": "3-333-333"},
                    {"organization_id": org1.id, "phone": "8-923-666-13-13"}
                ])
            )

            org2 = models.Organization(name='ИП "Молоко и Мясо"', building_id=buildings[1].id)
            org2.activities = [food_activity]
            db.add(org2)
            await db.commit()
            await db.refresh(org2)

            await db.execute(
                insert(models.organization_phone).values(
                    {"organization_id": org2.id, "phone": "8-800-555-35-35"}
                )
            )

            org3 = models.Organization(name='ООО "Авто"', building_id=buildings[2].id)
            org3.activities = [truck]
            db.add(org3)
            await db.commit()
            await db.refresh(org3)

            await db.execute(
                insert(models.organization_phone).values(
                    {"organization_id": org3.id, "phone": "8-812-123-45-67"}
                )
            )

            await db.commit()
            print("✅ Database seeded successfully!")

        except Exception as e:
            print(f"❌ Error seeding database: {e}")
            await db.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(seed_data())
