from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

# Класс для загрузки переменных окружения
class Settings(BaseSettings):
    # Backend Settings
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    CORS_ORIGIN: str = Field(..., env="CORS_ORIGIN")

    # Database Settings
    # DATABASE_URL включает все параметры подключения
    DATABASE_URL: str = Field(..., env="DATABASE_URL")

    # Celery/Redis Settings
    CELERY_BROKER_URL: str = Field(..., env="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = Field(..., env="CELERY_RESULT_BACKEND")

    # Указываем Pydantic, что нужно читать переменные из файла .env
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()