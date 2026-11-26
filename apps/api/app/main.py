from fastapi import FastAPI

from app.core.database import database_status
from app.modules.geo.router import router as geo_router
from app.modules.weather.router import router as weather_router
from app.modules.precipitation.router import router as precipitation_router

app = FastAPI(title="AtmosAI")
app.include_router(geo_router)
app.include_router(weather_router)
app.include_router(precipitation_router)

@app.get("/health")
def health():
    database = database_status()
    ready = database["connected"] and database["postgis"] is not None
    return {
        "status": "ok" if ready else "degraded",
        "database": database,
    }
