from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    auth_required: bool = True
    demo_api_key: str | None = None
    demo_tenant_id: str = "demo-tenant"

    aws_region: str = "us-east-1"
    textract_enabled: bool = False
    comprehend_enabled: bool = False
    bedrock_enabled: bool = False
    bedrock_model_id: str | None = None

    max_batch_documents: int = Field(default=20, ge=1)
    max_document_mb: int = Field(default=10, ge=1)
    max_document_pages: int = Field(default=25, ge=1)
    max_batch_pages: int = Field(default=100, ge=1)
    max_concurrent_documents: int = Field(default=5, ge=1)
    default_privacy_mode: str = "sanitized"


settings = Settings()
