"""
Habilidad Concreta: BovedaSkill
================================
Habilidad atómica para la lectura, escritura y exploración del sistema de memoria
de la bóveda de Obsidian (`raw/`, `wiki/`, `outputs/`).

Operaciones Soportadas:
- action="read": Lee el contenido de un archivo Markdown en la bóveda.
- action="write": Escribe o concatena contenido en la carpeta especificada (`outputs/`, `wiki/`, `raw/`).
- action="list": Lista los archivos Markdown presentes en una de las subcarpetas.
"""

import os
from pathlib import Path
from typing import Any, Dict
import aiofiles

from ..domain.ports.skill import ISkill
from ..infrastructure.config.settings import settings


class BovedaSkill(ISkill):
    """
    Habilidad atómica para interactuar con la memoria física de la bóveda Obsidian.
    """

    def __init__(self, base_vault_path: str = None):
        self._vault_base = Path(base_vault_path or r"C:\Users\migue\JARVIS_OS")

    @property
    def name(self) -> str:
        return "boveda_memory"

    @property
    def description(self) -> str:
        return (
            "Habilidad para acceder a la memoria de la bóveda local de Obsidian. "
            "Permite leer notas (action='read'), escribir respuestas o planes "
            "en 'outputs/' (action='write'), o listar archivos en 'raw', 'wiki' u 'outputs' (action='list')."
        )

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["read", "write", "list"],
                    "description": "Acción a realizar sobre la bóveda: 'read', 'write' o 'list'.",
                },
                "subfolder": {
                    "type": "string",
                    "enum": ["raw", "wiki", "outputs"],
                    "description": "Subdirectorio objetivo dentro de JARVIS_OS.",
                    "default": "raw",
                },
                "filename": {
                    "type": "string",
                    "description": "Nombre del archivo Markdown (ej. 'inbox.md', 'plan_hoy.md').",
                },
                "content": {
                    "type": "string",
                    "description": "Contenido Markdown a escribir (requerido si action='write').",
                },
                "append": {
                    "type": "boolean",
                    "description": "Si es True, concatena al final del archivo. Si es False, sobrescribe.",
                    "default": True,
                },
            },
            "required": ["action"],
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action")
        subfolder = kwargs.get("subfolder", "raw")
        filename = kwargs.get("filename", "")
        content = kwargs.get("content", "")
        append = kwargs.get("append", True)

        target_dir = self._vault_base / subfolder
        os.makedirs(target_dir, exist_ok=True)

        if action == "list":
            files = [f.name for f in target_dir.glob("*.md")]
            return {
                "success": True,
                "action": "list",
                "subfolder": subfolder,
                "total_files": len(files),
                "files": files[:50],
            }

        elif action == "read":
            if not filename:
                return {"success": False, "error": "Parámetro 'filename' es requerido para la acción 'read'."}
            
            if not filename.endswith(".md"):
                filename += ".md"

            filepath = target_dir / filename
            if not filepath.exists():
                return {"success": False, "error": f"El archivo '{filename}' no existe en {subfolder}/."}

            async with aiofiles.open(filepath, mode="r", encoding="utf-8") as f:
                data = await f.read()

            return {
                "success": True,
                "action": "read",
                "subfolder": subfolder,
                "filename": filename,
                "size_bytes": len(data.encode("utf-8")),
                "content": data,
            }

        elif action == "write":
            if not filename or not content:
                return {"success": False, "error": "Parámetros 'filename' y 'content' son requeridos para la acción 'write'."}

            if not filename.endswith(".md"):
                filename += ".md"

            filepath = target_dir / filename
            mode = "a" if append else "w"

            async with aiofiles.open(filepath, mode=mode, encoding="utf-8") as f:
                await f.write(content + ("\n\n" if append else ""))

            return {
                "success": True,
                "action": "write",
                "subfolder": subfolder,
                "filename": filename,
                "mode": "append" if append else "overwrite",
                "bytes_written": len(content.encode("utf-8")),
            }

        else:
            return {"success": False, "error": f"Acción '{action}' no reconocida."}
