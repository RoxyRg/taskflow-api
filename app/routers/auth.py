"""
Router de autenticación.
  POST /auth/register  → Crear cuenta nueva
  POST /auth/login     → Login y obtener JWT
  GET  /auth/me        → Ver perfil del usuario actual
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token, get_current_user
from app.core.config import settings
from app.models.user import User
from app.schemas.schemas import UserRegister, UserLogin, UserResponse, TokenResponse

router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo usuario",
)
def register(data: UserRegister, db: Session = Depends(get_db)):
    """
    Crea una cuenta nueva.

    - **username**: único, solo letras/números/_ (mín. 3 caracteres)
    - **email**: dirección válida y única
    - **password**: mínimo 8 caracteres, debe tener mayúscula y número
    """
    # Verificar duplicados
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El username '{data.username}' ya está en uso.",
        )
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El email ya está registrado.",
        )

    user = User(
        username=data.username,
        email=data.email,
        full_name=data.full_name,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Iniciar sesión",
)
def login(data: UserLogin, db: Session = Depends(get_db)):
    """
    Autentica al usuario y devuelve un **JWT Bearer token**.

    Usa el token en el header de cada request protegido:
    ```
    Authorization: Bearer <token>
    ```
    """
    user = db.query(User).filter(User.username == data.username.lower()).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cuenta desactivada.",
        )

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        user=user,
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Ver mi perfil",
)
def me(current_user: User = Depends(get_current_user)):
    """Retorna la información del usuario autenticado."""
    return current_user
