"""
Schemas Pydantic — validación de entrada/salida de la API.
Separan el modelo de BD del contrato de la API.
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from app.models.task import Priority, Status


# ═══════════════════════════════════════════════════
# AUTH SCHEMAS
# ═══════════════════════════════════════════════════

class UserRegister(BaseModel):
    username:  str       = Field(..., min_length=3, max_length=50, example="alan_mendez")
    email:     EmailStr  = Field(..., example="alan@example.com")
    full_name: Optional[str] = Field(None, max_length=100, example="Alan Méndez")
    password:  str       = Field(..., min_length=8, max_length=100, example="MiPassword123!")

    @validator("username")
    def username_alphanumeric(cls, v):
        if not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("El username solo puede tener letras, números, _ y -")
        return v.lower()

    @validator("password")
    def password_strength(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError("La contraseña debe tener al menos una mayúscula")
        if not any(c.isdigit() for c in v):
            raise ValueError("La contraseña debe tener al menos un número")
        return v


class UserLogin(BaseModel):
    username: str = Field(..., example="alan_mendez")
    password: str = Field(..., example="MiPassword123!")


class UserResponse(BaseModel):
    id:        int
    username:  str
    email:     str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    expires_in:   int  # minutos
    user:         UserResponse


# ═══════════════════════════════════════════════════
# TASK SCHEMAS
# ═══════════════════════════════════════════════════

class TaskCreate(BaseModel):
    title:       str            = Field(..., min_length=1, max_length=200, example="Terminar el proyecto")
    description: Optional[str]  = Field(None, max_length=1000, example="Subir los archivos a GitHub")
    priority:    Priority       = Field(Priority.MEDIUM, example="medium")
    category:    Optional[str]  = Field(None, max_length=50, example="trabajo")
    due_date:    Optional[datetime] = Field(None, example="2025-12-31T23:59:00")


class TaskUpdate(BaseModel):
    title:       Optional[str]      = Field(None, min_length=1, max_length=200)
    description: Optional[str]      = Field(None, max_length=1000)
    status:      Optional[Status]   = None
    priority:    Optional[Priority] = None
    category:    Optional[str]      = Field(None, max_length=50)
    due_date:    Optional[datetime] = None


class TaskResponse(BaseModel):
    id:          int
    title:       str
    description: Optional[str]
    status:      str
    priority:    str
    category:    Optional[str]
    due_date:    Optional[datetime]
    created_at:  datetime
    updated_at:  Optional[datetime]
    owner_id:    int

    class Config:
        from_attributes = True


class TaskList(BaseModel):
    total:  int
    tasks:  List[TaskResponse]


class TaskStats(BaseModel):
    total:       int
    pending:     int
    in_progress: int
    done:        int
    cancelled:   int
    by_priority: dict
    by_category: dict


# ═══════════════════════════════════════════════════
# ERROR SCHEMA
# ═══════════════════════════════════════════════════

class ErrorResponse(BaseModel):
    detail: str
    code:   Optional[str] = None
