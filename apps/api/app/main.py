from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import database_status
from app.modules.ai.router import router as ai_router
from app.modules.alerts.router import router as alerts_router
from app.modules.geo.router import router as geo_router
from app.modules.precipitation.router import router as precipitation_router
from app.modules.summary.router import router as summary_router
from app.modules.weather.router import router as weather_router

app = FastAPI(title="AtmosAI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(geo_router)
app.include_router(weather_router)
app.include_router(precipitation_router)
app.include_router(alerts_router)
app.include_router(summary_router)
app.include_router(ai_router)

@app.get("/health")
def health():
    database = database_status()
    ready = database["connected"] and database["postgis"] is not None
    return {
        "status": "ok" if ready else "degraded",
        "database": database,
    }
