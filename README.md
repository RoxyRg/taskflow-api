# ⚡ TaskFlow API

API REST completa de gestión de tareas, construida con **FastAPI**, **SQLite** y autenticación **JWT**.  
Incluye documentación automática, tests, filtros avanzados y arquitectura lista para producción.

![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square&logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite)
![JWT](https://img.shields.io/badge/Auth-JWT-orange?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## ✨ Características

- 🔐 **Autenticación JWT** — registro, login, tokens Bearer
- ✅ **CRUD completo** de tareas por usuario autenticado
- 🔍 **Filtros y búsqueda** — por estado, prioridad, categoría y texto
- 📊 **Estadísticas** — resumen por estado, prioridad y categoría
- 🛡 **Aislamiento por usuario** — cada quien solo ve sus datos
- 🗑 **Soft delete** — las tareas eliminadas se conservan en BD
- 📄 **Documentación automática** — Swagger UI en `/docs`
- 🧪 **Tests incluidos** — 12 tests con pytest
- 🏗 **Arquitectura limpia** — routers, modelos, schemas y core separados

---

## 🚀 Instalación y ejecución

```bash
# Clonar repositorio
git clone https://github.com/RoxyRg/taskflow-api.git
cd taskflow-api

# Crear entorno virtual
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar servidor
uvicorn main:app --reload
```

Abre tu navegador en **http://localhost:8000/docs** para ver la documentación interactiva.

---

## 📋 Endpoints

### Autenticación
| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/auth/register` | Crear cuenta nueva |
| `POST` | `/auth/login` | Login → JWT token |
| `GET` | `/auth/me` | Ver mi perfil |

### Tareas *(requieren JWT)*
| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/tasks/` | Listar mis tareas (con filtros) |
| `POST` | `/tasks/` | Crear tarea |
| `GET` | `/tasks/stats` | Ver estadísticas |
| `GET` | `/tasks/{id}` | Ver tarea por ID |
| `PUT` | `/tasks/{id}` | Actualizar tarea |
| `DELETE` | `/tasks/{id}` | Eliminar tarea |

### Sistema
| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/health` | Estado de la API |
| `GET` | `/docs` | Swagger UI |

---

## 🔐 Autenticación

**1. Registrarse:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alan","email":"alan@example.com","password":"MiPass123"}'
```

**2. Login:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alan","password":"MiPass123"}'
```

**3. Usar el token:**
```bash
curl http://localhost:8000/tasks/ \
  -H "Authorization: Bearer <tu_token_aqui>"
```

---

## 📝 Crear una tarea

```bash
curl -X POST http://localhost:8000/tasks/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Terminar el proyecto",
    "description": "Subir a GitHub y actualizar el README",
    "priority": "high",
    "category": "trabajo",
    "due_date": "2025-12-31T23:59:00"
  }'
```

---

## 🔍 Filtros disponibles

```
GET /tasks/?status=pending
GET /tasks/?priority=high
GET /tasks/?category=trabajo
GET /tasks/?search=proyecto
GET /tasks/?status=pending&priority=high&limit=10
```

---

## 🧪 Ejecutar tests

```bash
pytest tests/ -v
```

12 tests que cubren: autenticación, CRUD, aislamiento entre usuarios y estadísticas.

---

## 🏗 Estructura del proyecto

```
taskflow-api/
├── main.py                     # Punto de entrada, configuración FastAPI
├── requirements.txt
├── app/
│   ├── core/
│   │   ├── config.py           # Variables de configuración
│   │   ├── database.py         # SQLAlchemy setup, sesiones
│   │   └── security.py         # JWT, hashing, dependency auth
│   ├── models/
│   │   ├── user.py             # Modelo BD: Usuario
│   │   └── task.py             # Modelo BD: Tarea (con enums)
│   ├── schemas/
│   │   └── schemas.py          # Pydantic schemas (validación I/O)
│   └── routers/
│       ├── auth.py             # Endpoints /auth/
│       └── tasks.py            # Endpoints /tasks/
└── tests/
    └── test_api.py             # 12 tests con pytest
```

---

## ⚙️ Variables de entorno

| Variable | Default | Descripción |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./taskflow.db` | URL de la base de datos |
| `SECRET_KEY` | *(ver config.py)* | Clave secreta para JWT — **¡cambiar en producción!** |
| `TOKEN_EXPIRE` | `60` | Expiración del token en minutos |
| `DEBUG` | `false` | Modo debug |

---

## 🛠 Stack técnico

- **[FastAPI](https://fastapi.tiangolo.com/)** — framework web moderno y rápido
- **[SQLAlchemy](https://www.sqlalchemy.org/)** — ORM para la base de datos
- **[Pydantic v2](https://docs.pydantic.dev/)** — validación de datos
- **[python-jose](https://github.com/mpdavis/python-jose)** — manejo de JWT
- **[passlib + bcrypt](https://passlib.readthedocs.io/)** — hashing seguro de contraseñas
- **[pytest](https://pytest.org/)** — framework de testing

---

## 👤 Autor

**Alan Méndez** — [github.com/RoxyRg](https://github.com/RoxyRg)

---

## 📄 Licencia

MIT
