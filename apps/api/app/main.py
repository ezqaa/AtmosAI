from fastapi import FastAPI

from app.core.database import database_status

app = FastAPI(title="AtmosAI")


@app.get("/health")
def health():
    database = database_status()
    ready = database["connected"] and database["postgis"] is not None
    return {
        "status": "ok" if ready else "degraded",
        "database": database,
    }
