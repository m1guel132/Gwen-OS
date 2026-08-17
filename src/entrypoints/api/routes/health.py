"""
Driving Adapter: FastAPI Health Routes
======================================
Endpoints de telemetría que actúan como puertos de entrada (Driving Ports)
del sistema. Consumen el caso de uso SystemHealthCheckUseCase.
"""

from fastapi import APIRouter, Depends
from typing import Any

router = APIRouter(prefix="/health", tags=["Health & Telemetry"])


def _get_health_use_case():
    """
    Factory de dependencias que será sobreescrita en la Composition Root
    (main.py) mediante app.dependency_overrides.
    """
    raise NotImplementedError("Health use case not injected")


@router.get("/", summary="Estado general de todos los servicios")
async def health_all(use_case=Depends(_get_health_use_case)) -> dict[str, Any]:
    report = await use_case.execute()
    return {
        "status": "healthy" if report.all_healthy else "degraded",
        "services_up": report.healthy_count,
        "services_total": report.total_count,
        "avg_latency_ms": report.avg_latency_ms,
        "checked_at": report.checked_at.isoformat(),
        "services": [
            {
                "name": s.service_name,
                "healthy": s.is_healthy,
                "latency_ms": s.latency_ms,
                "endpoint": s.endpoint,
                "details": s.details,
            }
            for s in report.services
        ],
    }


@router.get("/ollama", summary="Estado del motor de inferencia Ollama")
async def health_ollama(use_case=Depends(_get_health_use_case)) -> dict[str, Any]:
    report = await use_case.execute()
    for s in report.services:
        if "ollama" in s.service_name.lower():
            return {
                "name": s.service_name,
                "healthy": s.is_healthy,
                "latency_ms": s.latency_ms,
                "details": s.details,
            }
    return {"error": "Ollama health checker not registered"}


@router.get("/notion", summary="Estado de la API de Notion")
async def health_notion(use_case=Depends(_get_health_use_case)) -> dict[str, Any]:
    report = await use_case.execute()
    for s in report.services:
        if "notion" in s.service_name.lower():
            return {
                "name": s.service_name,
                "healthy": s.is_healthy,
                "latency_ms": s.latency_ms,
                "details": s.details,
            }
    return {"error": "Notion health checker not registered"}


@router.get("/n8n", summary="Estado del orquestador n8n")
async def health_n8n(use_case=Depends(_get_health_use_case)) -> dict[str, Any]:
    report = await use_case.execute()
    for s in report.services:
        if "n8n" in s.service_name.lower():
            return {
                "name": s.service_name,
                "healthy": s.is_healthy,
                "latency_ms": s.latency_ms,
                "details": s.details,
            }
    return {"error": "n8n health checker not registered"}
