from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from services.api.app.api.batches import router as batches_router
from services.api.app.api.documents import router as documents_router
from services.api.app.api.exports import router as exports_router
from services.api.app.api.health import router as health_router
from services.api.app.api.records import router as records_router
from services.api.app.api.uploads import router as uploads_router
from services.api.app.config import settings

app = FastAPI(
    title="T.R.U.S.T. Document Intelligence API",
    version="0.4.0",
    description="Privacy-aware document intake and normalization for property operations.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_origin_regex=settings.cors_allowed_origin_regex,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Content-Type", "X-API-Key"],
    expose_headers=["Content-Disposition"],
)

app.include_router(health_router)
app.include_router(batches_router, prefix="/v1")
app.include_router(documents_router, prefix="/v1")
app.include_router(records_router, prefix="/v1")
app.include_router(exports_router, prefix="/v1")
app.include_router(uploads_router, prefix="/v1")
