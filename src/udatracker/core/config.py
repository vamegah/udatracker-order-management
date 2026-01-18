import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    """Application configuration."""

    # Flask
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    FLASK_ENV: str = os.getenv("FLASK_ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"

    # Database
    SQLALCHEMY_DATABASE_URI: str = os.getenv("DATABASE_URL", "sqlite:///udatracker.db")
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False

    # Testing
    TESTING: bool = False
    TEST_DATABASE_URI: str = "sqlite:///:memory:"

    @classmethod
    def get_config(cls) -> "Config":
        """Factory method to get appropriate config."""
        env = os.getenv("FLASK_ENV", "development")
        configs = {
            "development": DevelopmentConfig,
            "testing": TestingConfig,
            "production": ProductionConfig,
        }
        return configs.get(env, DevelopmentConfig)()


@dataclass
class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG: bool = True


@dataclass
class TestingConfig(Config):
    """Testing configuration."""

    TESTING: bool = True
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///:memory:"


@dataclass
class ProductionConfig(Config):
    """Production configuration."""

    DEBUG: bool = False
    SECRET_KEY: Optional[str] = os.getenv("SECRET_KEY")

    def __post_init__(self):
        if not self.SECRET_KEY:
            raise ValueError("SECRET_KEY must be set in production")
