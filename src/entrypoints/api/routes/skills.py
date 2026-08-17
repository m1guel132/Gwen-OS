"""
Driving Adapter: FastAPI Skills Routes
======================================
Endpoints para exponer el catálogo de herramientas al LLM (Ollama Tool Calling)
y disparar la ejecución asíncrona de habilidades atómicas.
"""

from fastapi import APIRouter, Depends, Body
from typing import Any, Dict

router = APIRouter(prefix="/api/v1/skills", tags=["Skills Engine"])


def _get_skills_use_case():
    """Factory sobreescrita en Composition Root (main.py)."""
    raise NotImplementedError("Skills use case not injected")


@router.get("/", summary="Obtener catálogo de herramientas para Ollama Tool Calling")
async def list_skills(use_case=Depends(_get_skills_use_case)) -> Dict[str, Any]:
    """Retorna la lista de esquemas de herramientas registradas en formato OpenAPI/Ollama."""
    schemas = use_case.get_tool_schemas()
    return {
        "total_skills": len(schemas),
        "tools": schemas,
    }


@router.post("/execute", summary="Ejecutar una habilidad atómica por nombre")
async def execute_skill(
    skill_name: str,
    payload: Dict[str, Any] = Body(default={}),
    use_case=Depends(_get_skills_use_case),
) -> Dict[str, Any]:
    """
    Ejecuta una habilidad específica.

    Args:
        skill_name: Identificador único de la habilidad (ej. 'boveda_memory').
        payload: Argumentos para la habilidad.
    """
    return await use_case.execute(skill_name, payload)
