from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "product_display"

    SECRET_KEY: str = "change-this-secret"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    BACKEND_HOST: str = "192.168.0.109"
    BACKEND_PORT: int = 8001

    class Config:
        env_file = ".env"

settings = Settings()
