"""
Entidad de Dominio: Note
========================
Representa una nota atómica del sistema PKM. Esta entidad es un Value Object
inmutable que encapsula la estructura semántica de una nota independientemente
de su origen (Notion, Obsidian, filesystem plano).

Decisión de Diseño:
- Se utiliza dataclass(frozen=True) para garantizar inmutabilidad. Las notas
  son snapshots de un estado; las mutaciones generan nuevas instancias.
- Los campos opcionales usan valores por defecto para permitir la construcción
  parcial desde adaptadores que no proveen todos los campos (ej. un adapter
  de filesystem no tendrá notion_id).
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class Note:
    """
    Entidad central del dominio PKM.

    Attributes:
        title: Título descriptivo de la nota.
        area: Área temática clasificada (ej. 'Matemáticas', 'Python').
                Valor 'INBOX' indica que aún no ha sido procesada por el LLM.
        priority: Nivel de prioridad asignado por inferencia semántica.
        content: Cuerpo textual de la nota en formato plano o Markdown.
        notion_id: Identificador UUID de la página en Notion (puede ser None
                   si la nota fue creada localmente en Obsidian).
        source_url: URL de origen si la nota proviene de ingesta web.
        estimated_minutes: Tiempo estimado de procesamiento/estudio en minutos.
        created_at: Timestamp de creación (ISO 8601).
        tags: Lista de etiquetas semánticas para enlaces bidireccionales.
    """
    title: str
    area: str = "INBOX"
    priority: str = "Normal"
    content: str = ""
    notion_id: Optional[str] = None
    source_url: Optional[str] = None
    estimated_minutes: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    tags: tuple[str, ...] = field(default_factory=tuple)

    def is_classified(self) -> bool:
        """Determina si la nota ya fue procesada por el motor de inferencia."""
        return self.area != "INBOX"

    def to_markdown(self) -> str:
        """
        Serializa la entidad a formato Markdown con Frontmatter YAML.
        Este método pertenece al dominio porque la representación Markdown
        es parte del lenguaje ubicuo del sistema PKM (Obsidian lo consume
        nativamente).
        """
        lines = [
            "---",
            f'title: "{self.title}"',
            f'area: "{self.area}"',
            f'prioridad: "{self.priority}"',
        ]
        if self.notion_id:
            lines.append(f'notion_id: "{self.notion_id}"')
        if self.source_url:
            lines.append(f'source_url: "{self.source_url}"')
        if self.estimated_minutes:
            lines.append(f"tiempo_estimado: {self.estimated_minutes}")
        lines.append(f'created_at: "{self.created_at.isoformat()}"')
        if self.tags:
            tags_str = ", ".join(f'"{t}"' for t in self.tags)
            lines.append(f"tags: [{tags_str}]")
        lines.extend([
            "---",
            "",
            f"# {self.title}",
            "",
            f"- **Área:** #{self.area.replace(' ', '_')}",
            f"- **Prioridad:** {self.priority}",
        ])
        if self.estimated_minutes:
            lines.append(f"- **Tiempo Estimado:** {self.estimated_minutes} min")
        lines.extend([
            f"- **Exportado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "",
            "## Contenido",
            "",
            self.content if self.content else "_Nota sincronizada desde Notion DB_",
            "",
        ])
        return "\n".join(lines)

    def with_classification(self, area: str, priority: str = "Normal",
                            estimated_minutes: int = 0) -> "Note":
        """
        Patrón de copia inmutable: retorna una nueva instancia con los
        campos de clasificación actualizados sin mutar el objeto original.
        """
        return Note(
            title=self.title,
            area=area,
            priority=priority,
            content=self.content,
            notion_id=self.notion_id,
            source_url=self.source_url,
            estimated_minutes=estimated_minutes,
            created_at=self.created_at,
            tags=self.tags,
        )
