from services.api.app.utils.hashing import sha256_bytes


class DuplicateService:
    def fingerprint(self, content: bytes) -> str:
        return sha256_bytes(content)

    def is_duplicate(self, fingerprint: str, seen: set[str]) -> bool:
        return fingerprint in seen
