"""
Driving Adapter: FastAPI Sync Routes
=====================================
Endpoints para disparar manualmente los casos de uso de sincronización ETL.
"""

from fastapi import APIRouter, Depends
from typing import Any

router = APIRouter(prefix="/api/v1", tags=["Sync & Operations"])


def _get_sync_use_case():
    """Factory sobreescrita en Composition Root."""
    raise NotImplementedError("Sync use case not injected")


@router.post("/sync", summary="Ejecutar sincronización Notion → Obsidian")
async def trigger_sync(
    classify: bool = True,
    use_case=Depends(_get_sync_use_case),
) -> dict[str, Any]:
    """
    Dispara el pipeline ETL completo:
    Notion → (opcional: clasificación LLM) → Obsidian Vault.

    Args:
        classify: Si True, clasifica notas INBOX con Ollama antes de exportar.
    """
    result = await use_case.execute(classify_inbox=classify)
    return {
        "success": result.success,
        "total_fetched": result.total_fetched,
        "total_classified": result.total_classified,
        "total_persisted": result.total_persisted,
        "duration_seconds": round(result.duration_seconds, 2),
        "errors": result.errors,
    }
