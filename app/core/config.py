from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "PivotHire"
    MONGO_URI: str
    MONGO_DB_NAME: str = "pivothire"
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    FREE_APPLY_LIMIT_PER_MONTH: int = 5

    class Config:
        env_file = ".env"


settings = Settings()
