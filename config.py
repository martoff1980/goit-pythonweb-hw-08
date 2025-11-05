from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://contacts_db_alembic:1234@db:5432/contacts_db"

    class Config:
        env_file = ".env"

settings = Settings()
