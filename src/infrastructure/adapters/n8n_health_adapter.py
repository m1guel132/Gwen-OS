"""
Driven Adapter: N8nHealthAdapter
=================================
Sonda de salud para el orquestador n8n ejecutándose en localhost:5678.
"""

import time
import httpx

from ...domain.ports.health_checker import IHealthCheckPort, HealthStatus
from ..config.settings import settings


class N8nHealthAdapter(IHealthCheckPort):
    """Adaptador de sonda de salud para n8n."""

    def __init__(self, base_url: str = None):
        self._base_url = base_url or settings.n8n_base_url

    async def check(self) -> HealthStatus:
        start = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(self._base_url)
                elapsed = (time.perf_counter() - start) * 1000
                return HealthStatus(
                    service_name="n8n Orchestrator",
                    is_healthy=resp.status_code == 200,
                    latency_ms=round(elapsed, 2),
                    endpoint=self._base_url,
                    details=f"HTTP {resp.status_code}",
                )
        except Exception as e:
            elapsed = (time.perf_counter() - start) * 1000
            return HealthStatus(
                service_name="n8n Orchestrator",
                is_healthy=False,
                latency_ms=round(elapsed, 2),
                endpoint=self._base_url,
                details=str(e),
            )
