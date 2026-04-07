"""
Router de tareas — CRUD completo + filtros + estadísticas.
  GET    /tasks/           → Listar mis tareas (con filtros)
  POST   /tasks/           → Crear tarea
  GET    /tasks/stats      → Estadísticas del usuario
  GET    /tasks/{id}       → Ver tarea por ID
  PUT    /tasks/{id}       → Actualizar tarea
  DELETE /tasks/{id}       → Eliminar tarea (soft delete)
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
from collections import defaultdict

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.task import Task, Priority, Status
from app.schemas.schemas import (
    TaskCreate, TaskUpdate, TaskResponse, TaskList, TaskStats
)

router = APIRouter()


def get_task_or_404(task_id: int, user: User, db: Session) -> Task:
    """Helper: obtiene la tarea del usuario actual o lanza 404."""
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.owner_id == user.id,
        Task.is_deleted == False,
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarea con id={task_id} no encontrada.",
        )
    return task


# ─────────────────────────────────────────────────────────────────────────────

@router.get(
    "/",
    response_model=TaskList,
    summary="Listar mis tareas",
)
def list_tasks(
    status_filter:   Optional[str] = Query(None, alias="status",   description="pending|in_progress|done|cancelled"),
    priority_filter: Optional[str] = Query(None, alias="priority", description="low|medium|high|urgent"),
    category:        Optional[str] = Query(None, description="Filtrar por categoría"),
    search:          Optional[str] = Query(None, description="Buscar en título o descripción"),
    skip:            int           = Query(0,    ge=0, description="Paginación: offset"),
    limit:           int           = Query(20,   ge=1, le=100, description="Paginación: máximo resultados"),
    db:              Session       = Depends(get_db),
    current_user:    User          = Depends(get_current_user),
):
    """
    Retorna todas las tareas del usuario autenticado.

    Soporta filtros opcionales:
    - **status**: `pending`, `in_progress`, `done`, `cancelled`
    - **priority**: `low`, `medium`, `high`, `urgent`
    - **category**: texto exacto de categoría
    - **search**: búsqueda en título y descripción
    - **skip / limit**: paginación
    """
    query = db.query(Task).filter(
        Task.owner_id == current_user.id,
        Task.is_deleted == False,
    )

    if status_filter:
        query = query.filter(Task.status == status_filter)
    if priority_filter:
        query = query.filter(Task.priority == priority_filter)
    if category:
        query = query.filter(Task.category == category)
    if search:
        query = query.filter(
            Task.title.ilike(f"%{search}%") |
            Task.description.ilike(f"%{search}%")
        )

    total = query.count()
    tasks = query.order_by(Task.created_at.desc()).offset(skip).limit(limit).all()

    return TaskList(total=total, tasks=tasks)


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear tarea",
)
def create_task(
    data:         TaskCreate = ...,
    db:           Session    = Depends(get_db),
    current_user: User       = Depends(get_current_user),
):
    """Crea una nueva tarea para el usuario autenticado."""
    task = Task(
        title=data.title,
        description=data.description,
        priority=data.priority,
        category=data.category,
        due_date=data.due_date,
        owner_id=current_user.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get(
    "/stats",
    response_model=TaskStats,
    summary="Estadísticas de mis tareas",
)
def task_stats(
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    """
    Devuelve estadísticas agregadas de las tareas del usuario:
    total, por estado, por prioridad y por categoría.
    """
    tasks = db.query(Task).filter(
        Task.owner_id == current_user.id,
        Task.is_deleted == False,
    ).all()

    by_status   = defaultdict(int)
    by_priority = defaultdict(int)
    by_category = defaultdict(int)

    for t in tasks:
        by_status[t.status] += 1
        by_priority[t.priority] += 1
        if t.category:
            by_category[t.category] += 1

    return TaskStats(
        total=len(tasks),
        pending=by_status.get("pending", 0),
        in_progress=by_status.get("in_progress", 0),
        done=by_status.get("done", 0),
        cancelled=by_status.get("cancelled", 0),
        by_priority=dict(by_priority),
        by_category=dict(by_category),
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Ver tarea por ID",
)
def get_task(
    task_id:      int,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    """Retorna los detalles de una tarea específica. Solo el dueño puede verla."""
    return get_task_or_404(task_id, current_user, db)


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Actualizar tarea",
)
def update_task(
    task_id:      int,
    data:         TaskUpdate,
    db:           Session    = Depends(get_db),
    current_user: User       = Depends(get_current_user),
):
    """
    Actualiza uno o más campos de una tarea.
    Solo se actualizan los campos enviados (PATCH semántico dentro de PUT).
    """
    task = get_task_or_404(task_id, current_user, db)

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar tarea",
)
def delete_task(
    task_id:      int,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    """
    Elimina (soft delete) una tarea. El registro se conserva en la BD
    pero deja de aparecer en los listados.
    """
    task = get_task_or_404(task_id, current_user, db)
    task.is_deleted = True
    db.commit()
