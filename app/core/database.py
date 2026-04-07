"""
Configuración de la base de datos con SQLAlchemy.
Usa SQLite por defecto (sin servidor, archivo local).
Para producción: cambiar DATABASE_URL a PostgreSQL o MySQL.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# SQLite local — para producción usa:
# postgresql://user:password@localhost/taskflow
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}  # Solo necesario para SQLite
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency: provee una sesión de BD por request y la cierra al terminar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
