from fastapi import FastAPI
from src.routes.quote_routes import router

app = FastAPI(title="AMZ Freight Bidding Agent", version="0.1.0")
app.include_router(router, prefix="/api")

@app.get("/")
def root() -> dict:
    return {"service": "amz-freight-bidding-agent", "status": "ok"}
