import re
from io import BytesIO
from pathlib import PurePath

from fastapi import HTTPException, status
from pypdf import PdfReader

from services.api.app.config import settings


class PdfValidationService:
    _safe_filename = re.compile(r"[^A-Za-z0-9._ -]+")

    def sanitize_filename(self, filename: str | None) -> str:
        if not filename:
            raise HTTPException(status_code=422, detail="PDF filename is required")
        name = PurePath(filename.replace("\\", "/")).name
        name = self._safe_filename.sub("_", name).strip(" .")[:160]
        if not name.lower().endswith(".pdf"):
            raise HTTPException(status_code=415, detail="Only PDF files are accepted")
        return name

    def validate_size_and_magic(self, content: bytes) -> None:
        if not content.startswith(b"%PDF-"):
            raise HTTPException(status_code=415, detail="File content is not a valid PDF")
        max_bytes = settings.max_document_mb * 1024 * 1024
        if len(content) > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="PDF exceeds configured size limit",
            )

    def read_pages(self, content: bytes) -> tuple[int, list[str]]:
        try:
            reader = PdfReader(BytesIO(content), strict=False)
            if reader.is_encrypted and reader.decrypt("") == 0:
                raise HTTPException(status_code=422, detail="Encrypted PDF cannot be processed")
            page_count = len(reader.pages)
            if page_count < 1:
                raise HTTPException(status_code=422, detail="PDF contains no pages")
            if page_count > settings.max_document_pages:
                raise HTTPException(status_code=422, detail="PDF exceeds configured page limit")
            page_texts = [(page.extract_text() or "").strip() for page in reader.pages]
            return page_count, page_texts
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=422, detail="PDF could not be parsed") from exc
