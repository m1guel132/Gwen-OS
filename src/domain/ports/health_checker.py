"""
Puerto (Driven Port): IHealthCheckPort
=======================================
Contrato abstracto para sondas de salud (Health Probes) de servicios
externos. Cada adaptador de infraestructura implementa este contrato
para exponer métricas de latencia y disponibilidad.

Decisión de Diseño:
- Se utiliza un dataclass `HealthStatus` como DTO (Data Transfer Object)
  para transportar los resultados de telemetría de forma tipada entre
  capas, evitando diccionarios anónimos.
- La latencia se mide en milisegundos (float) para compatibilidad con
  dashboards de observabilidad (Grafana, Streamlit).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class HealthStatus:
    """
    DTO que encapsula el resultado de una sonda de salud.

    Attributes:
        service_name: Identificador legible del servicio (ej. 'Ollama').
        is_healthy: True si el servicio responde correctamente.
        latency_ms: Tiempo de respuesta medido en milisegundos.
        endpoint: URL o ruta del endpoint verificado.
        details: Información adicional (versión, modelos disponibles, etc.).
        checked_at: Timestamp de la verificación.
    """
    service_name: str
    is_healthy: bool
    latency_ms: float = 0.0
    endpoint: str = ""
    details: str = ""
    checked_at: datetime = None

    def __post_init__(self):
        if self.checked_at is None:
            # Workaround para frozen dataclass: usar object.__setattr__
            object.__setattr__(self, "checked_at", datetime.now())


class IHealthCheckPort(ABC):
    """
    Interfaz abstracta para sondas de salud de servicios externos.
    """

    @abstractmethod
    async def check(self) -> HealthStatus:
        """
        Ejecuta la sonda de salud contra el servicio externo.

        Returns:
            HealthStatus con métricas de latencia y disponibilidad.
        """
        ...
