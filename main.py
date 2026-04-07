"""
╔══════════════════════════════════════════════════════════╗
║   TaskFlow API — REST API de Gestión de Tareas           ║
║   Author: Alan Méndez  |  github.com/RoxyRg             ║
║   Stack:  FastAPI + SQLite + JWT Auth                    ║
╚══════════════════════════════════════════════════════════╝

Endpoints disponibles:
  POST   /auth/register        → Registrar usuario
  POST   /auth/login           → Login, obtener JWT token
  GET    /tasks/               → Listar mis tareas
  POST   /tasks/               → Crear tarea
  GET    /tasks/{id}           → Ver tarea por ID
  PUT    /tasks/{id}           → Actualizar tarea
  DELETE /tasks/{id}           → Eliminar tarea
  GET    /tasks/stats          → Estadísticas del usuario
  GET    /health               → Health check
  GET    /docs                 → Swagger UI (auto-generado)
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.routers import auth, tasks

# ── Crear tablas en la DB al arrancar ─────────────────────────────────────────
Base.metadata.create_all(bind=engine)

# ── Inicializar app ───────────────────────────────────────────────────────────
app = FastAPI(
    title="TaskFlow API",
    description="""
## API REST de Gestión de Tareas con Autenticación JWT

Desarrollada con **FastAPI**, **SQLite** y autenticación segura con **JWT tokens**.

### Funcionalidades:
- ✅ Registro e inicio de sesión de usuarios
- ✅ Autenticación con JWT Bearer tokens
- ✅ CRUD completo de tareas (crear, leer, actualizar, eliminar)
- ✅ Filtrado por estado, prioridad y categoría
- ✅ Estadísticas del usuario
- ✅ Cada usuario solo ve sus propias tareas

### Autor: Alan Méndez — [github.com/RoxyRg](https://github.com/RoxyRg)
    """,
    version="1.0.0",
    contact={
        "name": "Alan Méndez",
        "url": "https://github.com/RoxyRg",
    },
    license_info={"name": "MIT"},
)

# ── CORS — permite llamadas desde cualquier frontend ──────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Registrar routers ─────────────────────────────────────────────────────────
app.include_router(auth.router,  prefix="/auth",  tags=["Autenticación"])
app.include_router(tasks.router, prefix="/tasks", tags=["Tareas"])


@app.get("/health", tags=["Sistema"])
def health_check():
    """Verifica que la API esté funcionando."""
    return {
        "status": "ok",
        "service": "TaskFlow API",
        "version": "1.0.0",
        "author": "Alan Méndez (RoxyRg)",
    }


@app.get("/", tags=["Sistema"])
def root():
    return {
        "message": "Bienvenido a TaskFlow API",
        "docs": "/docs",
        "health": "/health",
    }
