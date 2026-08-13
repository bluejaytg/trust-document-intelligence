from fastapi import FastAPI

from services.api.app.api.batches import router as batches_router
from services.api.app.api.health import router as health_router

app = FastAPI(
    title="T.R.U.S.T. Document Intelligence API",
    version="0.1.0",
    description="Privacy-aware document intake and normalization for property operations.",
)

app.include_router(health_router)
app.include_router(batches_router, prefix="/v1")
