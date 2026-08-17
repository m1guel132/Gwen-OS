"""
Caso de Uso: SystemHealthCheckUseCase
=====================================
Ejecuta sondas de salud contra todos los servicios del ecosistema PKM
y agrega los resultados en un reporte unificado de telemetría.

Decisión de Diseño:
- Se inyecta una lista de IHealthCheckPort (Strategy Pattern) en lugar
  de acoplar el caso de uso a servicios específicos. Agregar un nuevo
  servicio al dashboard solo requiere registrar un nuevo adaptador,
  sin modificar este código (Open/Closed Principle).
"""

from dataclasses import dataclass, field
from datetime import datetime

from ..ports.health_checker import IHealthCheckPort, HealthStatus


@dataclass
class SystemHealthReport:
    """Reporte agregado de salud de todos los servicios."""
    services: list[HealthStatus] = field(default_factory=list)
    checked_at: datetime = field(default_factory=datetime.now)

    @property
    def all_healthy(self) -> bool:
        return all(s.is_healthy for s in self.services)

    @property
    def healthy_count(self) -> int:
        return sum(1 for s in self.services if s.is_healthy)

    @property
    def total_count(self) -> int:
        return len(self.services)

    @property
    def avg_latency_ms(self) -> float:
        if not self.services:
            return 0.0
        return sum(s.latency_ms for s in self.services) / len(self.services)


class SystemHealthCheckUseCase:
    """
    Caso de uso que agrega las sondas de salud de N servicios registrados.

    Dependencias inyectadas:
        health_checkers: Lista de adaptadores que implementan IHealthCheckPort.
    """

    def __init__(self, health_checkers: list[IHealthCheckPort]):
        self._checkers = health_checkers

    async def execute(self) -> SystemHealthReport:
        """
        Ejecuta todas las sondas de salud de forma secuencial y
        retorna un reporte agregado.

        Returns:
            SystemHealthReport con el estado de cada servicio.
        """
        report = SystemHealthReport()

        for checker in self._checkers:
            try:
                status = await checker.check()
            except Exception as e:
                status = HealthStatus(
                    service_name=checker.__class__.__name__,
                    is_healthy=False,
                    details=f"Excepción no controlada: {str(e)}"
                )
            report.services.append(status)

        return report
