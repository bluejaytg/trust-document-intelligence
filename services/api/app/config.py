from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    auth_required: bool = True
    demo_api_key: str | None = None
    demo_tenant_id: str = "demo-tenant"

    aws_region: str = "us-east-1"
    aws_processing_enabled: bool = False
    cloud_state_enabled: bool = False
    document_bucket: str | None = None
    state_table: str | None = None
    intake_queue_url: str | None = None
    textract_completion_queue_url: str | None = None
    textract_sns_topic_arn: str | None = None
    textract_publish_role_arn: str | None = None
    document_kms_key_arn: str | None = None

    cors_allowed_origins: str = "http://localhost:5173"
    cors_allowed_origin_regex: str | None = None

    textract_enabled: bool = False
    comprehend_enabled: bool = False
    bedrock_enabled: bool = False
    bedrock_model_id: str | None = None
    pii_score_threshold: float = Field(default=0.80, ge=0, le=1)

    max_batch_documents: int = Field(default=20, ge=1)
    max_document_mb: int = Field(default=10, ge=1)
    max_document_pages: int = Field(default=25, ge=1)
    max_batch_pages: int = Field(default=100, ge=1)
    max_concurrent_documents: int = Field(default=5, ge=1)
    default_privacy_mode: str = "sanitized"

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_allowed_origins.split(",") if origin.strip()]


settings = Settings()
