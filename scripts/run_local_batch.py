from pathlib import Path

from services.api.app.services.duplicate_service import DuplicateService


def main() -> None:
    service = DuplicateService()
    samples = Path("samples/sanitized")
    fingerprints: set[str] = set()

    for path in sorted(samples.glob("*.pdf")):
        fingerprint = service.fingerprint(path.read_bytes())
        duplicate = service.is_duplicate(fingerprint, fingerprints)
        print(f"{path.name}: duplicate={duplicate} sha256={fingerprint}")
        fingerprints.add(fingerprint)


if __name__ == "__main__":
    main()
