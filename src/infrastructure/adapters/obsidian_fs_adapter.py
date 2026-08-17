"""
Driven Adapter: ObsidianFileSystemAdapter
==========================================
Implementación concreta del puerto INoteRepository para la persistencia
de notas como archivos Markdown en disco local (Obsidian Vault).

Trade-off:
- Se usa aiofiles para I/O asíncrono de disco, manteniendo consistencia
  con el modelo de concurrencia del event loop de asyncio.
- El método save() genera el nombre de archivo sanitizado a partir
  del título de la nota, previniendo errores en rutas de Windows.
"""

import os
import re
from typing import Optional

import aiofiles

from ...domain.models.note import Note
from ...domain.ports.note_repository import INoteRepository
from ..config.settings import settings


class ObsidianFileSystemAdapter(INoteRepository):
    """
    Adaptador de persistencia que escribe/lee notas como archivos .md
    en la bóveda local de Obsidian.
    """

    def __init__(self, vault_path: str = None):
        self._vault_path = vault_path or settings.obsidian_vault_path
        os.makedirs(self._vault_path, exist_ok=True)

    def _sanitize_filename(self, title: str) -> str:
        """Elimina caracteres inválidos para rutas de Windows."""
        cleaned = re.sub(r'[<>:"/\\|?*]', '_', title)
        return cleaned.strip() or "nota_sin_titulo"

    async def fetch_all(self, filter_area: Optional[str] = None) -> list[Note]:
        """
        Lee todos los archivos .md del vault y los parsea como entidades Note.
        Nota: Implementación simplificada que lee el frontmatter YAML.
        """
        notes = []
        if not os.path.exists(self._vault_path):
            return notes

        for filename in os.listdir(self._vault_path):
            if not filename.endswith(".md"):
                continue
            filepath = os.path.join(self._vault_path, filename)
            async with aiofiles.open(filepath, "r", encoding="utf-8") as f:
                content = await f.read()

            # Parseo simplificado del frontmatter YAML
            title = filename.replace(".md", "")
            area = "General"
            priority = "Normal"

            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    frontmatter = parts[1]
                    for line in frontmatter.strip().split("\n"):
                        if line.startswith("title:"):
                            title = line.split(":", 1)[1].strip().strip('"')
                        elif line.startswith("area:"):
                            area = line.split(":", 1)[1].strip().strip('"')
                        elif line.startswith("prioridad:"):
                            priority = line.split(":", 1)[1].strip().strip('"')

            if filter_area and area != filter_area:
                continue

            notes.append(Note(title=title, area=area, priority=priority,
                              content=content))
        return notes

    async def fetch_by_id(self, note_id: str) -> Optional[Note]:
        filepath = os.path.join(self._vault_path, f"{note_id}.md")
        if not os.path.exists(filepath):
            return None
        async with aiofiles.open(filepath, "r", encoding="utf-8") as f:
            content = await f.read()
        return Note(title=note_id, content=content)

    async def save(self, note: Note) -> bool:
        """Serializa la entidad Note a Markdown y la escribe en disco."""
        filename = f"{self._sanitize_filename(note.title)}.md"
        filepath = os.path.join(self._vault_path, filename)
        try:
            async with aiofiles.open(filepath, "w", encoding="utf-8") as f:
                await f.write(note.to_markdown())
            return True
        except Exception:
            return False

    async def update_metadata(self, note_id: str, area: str,
                              priority: str = "Normal") -> bool:
        """
        Para el adaptador de filesystem, update_metadata re-escribe el archivo.
        Esto es un trade-off: simplicidad sobre eficiencia.
        """
        note = await self.fetch_by_id(note_id)
        if not note:
            return False
        updated_note = note.with_classification(area, priority)
        return await self.save(updated_note)
