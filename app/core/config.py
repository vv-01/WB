from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ollama_base_url: str

    class Config:
        env_file = ".env"

settings = Settings()
