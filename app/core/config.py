from functools import lru_cache
from pydantic import AnyUrl, BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AWSSettings(BaseModel):
    region: str = Field(default="eu-west-1")
    ses_sender: str = Field(default="no-reply@example.com", description="SES verified sender email address")
    ses_configuration_set: str | None = Field(default=None)


class INESettings(BaseModel):
    base_url: AnyUrl = Field(default="https://www.ine.pt/api/dados")
    request_timeout_seconds: int = Field(default=30)
    max_retries: int = Field(default=3)


class SchedulerSettings(BaseModel):
    timezone: str = Field(default="Europe/Lisbon")
    weekly_digest_hour: int = Field(default=7)
    weekly_digest_minute: int = Field(default=0)


class CloudinarySettings(BaseModel):
    cloud_name: str = Field(default="demo")
    api_key: str = Field(default="demo")
    api_secret: str = Field(default="demo")
    pt_template_id: str = Field(default="market_fact_card_pt")
    en_template_id: str = Field(default="market_fact_card_en")


class OpenAISettings(BaseModel):
    api_key: str = Field(default="test-key")
    model_hook: str = Field(default="gpt-4o-mini")
    model_caption: str = Field(default="gpt-4o-mini")
    hook_temperature: float = Field(default=0.3)
    caption_temperature: float = Field(default=0.3)
    caption_temperature_en: float = Field(default=0.6)


class Settings(BaseSettings):
    database_url: str = Field(default="sqlite:///./local.db", alias="DATABASE_URL")
    aws: AWSSettings = Field(default_factory=AWSSettings)
    ine: INESettings = Field(default_factory=INESettings)
    scheduler: SchedulerSettings = Field(default_factory=SchedulerSettings)
    cloudinary: CloudinarySettings = Field(default_factory=CloudinarySettings)
    openai: OpenAISettings = Field(default_factory=OpenAISettings)
    api_key_header: str = Field(default="x-internal-token")
    api_key: str = Field(default="dev-token", description="Static API key for internal endpoints")

    model_config = SettingsConfigDict(env_nested_delimiter="__", env_file=".env", extra="allow")


@lru_cache
def get_settings() -> Settings:
    return Settings()
