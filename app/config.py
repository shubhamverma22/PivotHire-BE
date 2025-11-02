from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    APP_NAME: str = "PivotHire"
    API_PREFIX: str = "/api"
    MONGO_URI: str
    MONGO_DB: str = "pivothire"
    REDIS_URL: str = "redis://localhost:6379/0"
    JWT_SECRET: str
    JWT_ALGORITHM: str = Field("HS256", env=["JWT_ALGORITHM", "jwt_algorithm", "algorithm"])
    JWT_EXPIRE_MINUTES: int = 60
    STRIPE_API_KEY: str | None = None
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # ignore unused .env keys
    )

settings = Settings()
