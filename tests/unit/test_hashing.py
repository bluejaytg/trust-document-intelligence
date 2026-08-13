from services.api.app.utils.hashing import sha256_bytes


def test_sha256_bytes_is_deterministic() -> None:
    assert sha256_bytes(b"trust") == sha256_bytes(b"trust")
    assert sha256_bytes(b"trust") != sha256_bytes(b"TRUST")
