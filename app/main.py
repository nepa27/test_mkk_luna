from fastapi import FastAPI
from app.api.v1 import organizations, buildings

app = FastAPI(
    title="Organizations API",
    description="REST API для справочника Организаций, Зданий и Деятельности",
    version="1.0.0"
)

app.include_router(organizations.router, prefix="/api/v1", tags=["organizations"])
app.include_router(buildings.router, prefix="/api/v1", tags=["buildings"])

@app.get("/")
async def root():
    return {"message": "Organizations API. Docs: /docs"}
