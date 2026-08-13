from typing import Protocol


class PiiSanitizationPort(Protocol):
    def sanitize(self, text: str) -> str: ...


class AwsComprehendSanitizer:
    def sanitize(self, text: str) -> str:
        raise NotImplementedError("AWS Comprehend adapter is not connected yet")
