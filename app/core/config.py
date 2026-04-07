"""
Configuración central de la aplicación.
Las variables sensibles se pueden sobreescribir con variables de entorno.
"""

import os
from dataclasses import dataclass


@dataclass
class Settings:
    # Base de datos
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./taskflow.db")

    # JWT
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY",
        "taskflow-secret-key-change-this-in-production-alan-mendez-roxyRg"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("TOKEN_EXPIRE", "60"))

    # App
    APP_NAME: str = "TaskFlow API"
    VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"


settings = Settings()
