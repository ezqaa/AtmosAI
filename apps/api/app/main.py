from fastapi import FastAPI

app = FastAPI(title="AtmosAI")


@app.get("/health")
def health():
    return {"status": "ok"}