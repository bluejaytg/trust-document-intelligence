from typing import Protocol, TypeAlias

from services.api.app.models.aws_extraction import BedrockExtraction

# Compatibility alias for the parked gateway scaffold. A future implementation
# may rename the model itself, but should preserve its validated field contract.
StructuredExtraction: TypeAlias = BedrockExtraction


class IntelligenceProvider(Protocol):
    """Stable extraction contract implemented by all intelligence providers."""

    name: str

    def extract(self, *, text: str, document_type: str) -> StructuredExtraction:
        """Return schema-validated extraction data for untrusted document text."""
        ...
