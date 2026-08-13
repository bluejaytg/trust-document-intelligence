from fastapi import FastAPI

from services.api.app.api.batches import router as batches_router
from services.api.app.api.documents import router as documents_router
from services.api.app.api.exports import router as exports_router
from services.api.app.api.health import router as health_router
from services.api.app.api.records import router as records_router
from services.api.app.api.uploads import router as uploads_router

app = FastAPI(
    title="T.R.U.S.T. Document Intelligence API",
    version="0.3.0",
    description="Privacy-aware document intake and normalization for property operations.",
)

app.include_router(health_router)
app.include_router(batches_router, prefix="/v1")
app.include_router(documents_router, prefix="/v1")
app.include_router(records_router, prefix="/v1")
app.include_router(exports_router, prefix="/v1")
app.include_router(uploads_router, prefix="/v1")
