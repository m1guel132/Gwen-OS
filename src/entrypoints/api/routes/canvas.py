"""
Driving Adapter: FastAPI Canvas LMS Routes
==========================================
Endpoint para disparar la ingesta y sincronización proactiva de datos
de la plataforma Canvas LMS (Universidad EAN) hacia la Bóveda Obsidian.
"""

from fastapi import APIRouter, Depends
from typing import Any, Dict

from ....infrastructure.adapters.canvas_api_adapter import CanvasAPIAdapter

router = APIRouter(prefix="/api/v1/canvas", tags=["Canvas LMS Ingestion"])


def _get_canvas_adapter():
    return CanvasAPIAdapter()


@router.post("/sync", summary="Sincronizar cursos y tareas de Canvas LMS")
async def sync_canvas(adapter: CanvasAPIAdapter = Depends(_get_canvas_adapter)) -> Dict[str, Any]:
    """Inicia la extracción asíncrona de cursos y entregables de Canvas LMS."""
    return await adapter.sync_courses_to_vault()
