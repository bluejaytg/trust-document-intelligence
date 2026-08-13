from typing import Protocol


class OcrPort(Protocol):
    def extract_text(self, *, bucket: str, object_key: str) -> str: ...


class AwsTextractOcr:
    def extract_text(self, *, bucket: str, object_key: str) -> str:
        raise NotImplementedError("AWS Textract adapter is not connected yet")
