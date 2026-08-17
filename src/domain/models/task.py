"""
Entidad de Dominio: Task
========================
Representa una tarea capturada desde un sistema externo (Todoist, Notion).
Se distingue de Note en que Task es un elemento de acción con ciclo de vida
(pendiente → clasificada → completada), mientras que Note es un contenedor
de conocimiento persistente.

Decisión de Diseño:
- Task hereda el patrón de inmutabilidad de Note.
- El campo `raw_payload` preserva el JSON crudo del trigger para trazabilidad
  y debugging del pipeline sin pérdida de información.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Any


@dataclass(frozen=True)
class Task:
    """
    Entidad de dominio que modela una tarea procesable por el pipeline.

    Attributes:
        content: Texto descriptivo de la tarea (campo `content` de Todoist).
        category: Categoría asignada por inferencia LLM.
        priority: Prioridad inferida (Alta, Media, Baja).
        estimated_minutes: Tiempo estimado de ejecución.
        source_id: ID original en el sistema de origen (Todoist task ID).
        source_system: Nombre del sistema productor del evento.
        raw_payload: Diccionario crudo del JSON entrante para trazabilidad.
        processed_at: Timestamp de procesamiento por el pipeline.
    """
    content: str
    category: str = "Sin clasificar"
    priority: str = "Media"
    estimated_minutes: int = 30
    source_id: Optional[str] = None
    source_system: str = "todoist"
    raw_payload: dict[str, Any] = field(default_factory=dict)
    processed_at: datetime = field(default_factory=datetime.now)

    def is_processed(self) -> bool:
        """Verifica si la tarea ya fue procesada por el motor de inferencia."""
        return self.category != "Sin clasificar"

    def with_inference_result(self, category: str, priority: str,
                              estimated_minutes: int) -> "Task":
        """Retorna nueva instancia con los resultados de clasificación LLM."""
        return Task(
            content=self.content,
            category=category,
            priority=priority,
            estimated_minutes=estimated_minutes,
            source_id=self.source_id,
            source_system=self.source_system,
            raw_payload=self.raw_payload,
            processed_at=datetime.now(),
        )
