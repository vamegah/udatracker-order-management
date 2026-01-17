from pydantic import BaseSettings

class Settings(BaseSettings):
    app_name: str = "udatracker"
    database_url: str = "sqlite:///./udatracker.db"
    secret_key: str = "change-me"
    debug: bool = True

settings = Settings()
