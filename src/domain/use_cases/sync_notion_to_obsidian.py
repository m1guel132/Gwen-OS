"""
Caso de Uso: SyncNotionToObsidianUseCase
========================================
Orquesta el pipeline ETL completo:
  1. Consulta el repositorio de origen (Notion) a través del puerto INoteRepository.
  2. Opcionalmente clasifica notas no procesadas mediante ILLMService.
  3. Serializa cada Note a Markdown y persiste en el repositorio destino (Obsidian FS).

Principio de Diseño:
- Este caso de uso NO conoce detalles de HTTP, API Keys, ni rutas de filesystem.
  Opera exclusivamente con las abstracciones (Ports) inyectadas en el constructor.
- El patrón Constructor Injection garantiza que las dependencias sean resueltas
  en la composición root (Composition Root), no dentro de la lógica de negocio.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from ..ports.note_repository import INoteRepository
from ..ports.llm_service import ILLMService


@dataclass
class SyncResult:
    """DTO con el resultado de la operación de sincronización."""
    total_fetched: int = 0
    total_classified: int = 0
    total_persisted: int = 0
    errors: list[str] = field(default_factory=list)
    started_at: datetime = field(default_factory=datetime.now)
    finished_at: Optional[datetime] = None

    @property
    def duration_seconds(self) -> float:
        if self.finished_at:
            return (self.finished_at - self.started_at).total_seconds()
        return 0.0

    @property
    def success(self) -> bool:
        return len(self.errors) == 0 and self.total_persisted > 0


# Categorías académicas del dominio PKM del usuario
ACADEMIC_CATEGORIES = [
    "Matemáticas", "HTML y CSS", "Ciencias Sociales", "Quimica",
    "Fisica", "Biología", "Análisis de Imagen", "Análisis Textual",
    "Técnicas de Lectura", "Python", "Cyberseguridad", "Trend+Tech",
    "Estructura de datos", "Algebra lineal"
]


class SyncNotionToObsidianUseCase:
    """
    Caso de uso que sincroniza notas desde Notion hacia Obsidian,
    aplicando clasificación LLM a las notas no procesadas.

    Dependencias inyectadas (Constructor Injection):
        source_repo: Repositorio de origen (Notion API Adapter).
        target_repo: Repositorio de destino (Obsidian FS Adapter).
        llm_service: Servicio de inferencia para clasificación automática.
    """

    def __init__(
        self,
        source_repo: INoteRepository,
        target_repo: INoteRepository,
        llm_service: Optional[ILLMService] = None,
    ):
        self._source = source_repo
        self._target = target_repo
        self._llm = llm_service

    async def execute(self, classify_inbox: bool = True) -> SyncResult:
        """
        Ejecuta el pipeline ETL completo.

        Args:
            classify_inbox: Si True, clasifica notas con area='INBOX'
                           antes de persistirlas en destino.

        Returns:
            SyncResult con métricas de la operación.
        """
        result = SyncResult()

        # Fase 1: Extracción desde el repositorio de origen
        notes = await self._source.fetch_all()
        result.total_fetched = len(notes)

        if not notes:
            result.finished_at = datetime.now()
            return result

        # Fase 2: Transformación (clasificación LLM si aplica)
        processed_notes = []
        for note in notes:
            if classify_inbox and not note.is_classified() and self._llm:
                try:
                    classification = await self._llm.classify(
                        note.title, ACADEMIC_CATEGORIES
                    )
                    note = note.with_classification(
                        area=classification.get("area", "General"),
                        priority=classification.get("prioridad", "Normal"),
                        estimated_minutes=classification.get(
                            "tiempo_estimado_minutos", 30
                        ),
                    )
                    result.total_classified += 1

                    # Propagar clasificación de vuelta al origen
                    await self._source.update_metadata(
                        note.notion_id, note.area, note.priority
                    )
                except Exception as e:
                    result.errors.append(
                        f"Error clasificando '{note.title}': {str(e)}"
                    )

            processed_notes.append(note)

        # Fase 3: Carga (persistencia en repositorio destino)
        for note in processed_notes:
            try:
                saved = await self._target.save(note)
                if saved:
                    result.total_persisted += 1
            except Exception as e:
                result.errors.append(
                    f"Error persistiendo '{note.title}': {str(e)}"
                )

        result.finished_at = datetime.now()
        return result
