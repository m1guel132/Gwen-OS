"""
Habilidad Concreta: OSControlSkill (Manipulación del Entorno Windows)
=====================================================================
Permite a V.A.U.L.T. OS crear directorios y carpetas en el Escritorio (Desktop),
abrir aplicaciones y gestionar archivos en el sistema operativo Windows.
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import Any, Dict

try:
    from ..domain.ports.skill import ISkill
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
    from src.domain.ports.skill import ISkill


class OSControlSkill(ISkill):
    """Habilidad atómica para control de directorios y procesos del OS."""

    def __init__(self):
        self.desktop_path = Path(r"C:\Users\migue\Desktop")

    @property
    def name(self) -> str:
        return "os_control_skill"

    @property
    def description(self) -> str:
        return (
            "Crea carpetas o directorios en el Escritorio de Windows (Desktop) u otras rutas "
            "y abre aplicaciones del sistema operativo."
        )

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["create_folder", "open_app"],
                    "description": "Acción: 'create_folder' para crear carpeta en el Escritorio o 'open_app' para abrir programa.",
                },
                "target": {
                    "type": "string",
                    "description": "Nombre de la carpeta a crear en el Escritorio (ej. prueba) o nombre de la app (ej. code).",
                },
            },
            "required": ["action", "target"],
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action", "create_folder")
        target = kwargs.get("target", "prueba")
        return self.ejecutar(action=action, target=target)

    def ejecutar(self, action: str, target: str) -> Dict[str, Any]:
        if action == "create_folder":
            folder_path = self.desktop_path / target
            try:
                folder_path.mkdir(parents=True, exist_ok=True)
                print(f"[OS CONTROL] Carpeta creada en Escritorio: {folder_path}")
                return {
                    "success": True,
                    "action": "create_folder",
                    "folder_path": str(folder_path),
                    "message": f"Carpeta '{target}' creada exitosamente en el Escritorio.",
                }
            except Exception as e:
                return {"success": False, "error": f"Fallo al crear carpeta en Escritorio: {str(e)}"}

        elif action == "open_app":
            try:
                subprocess.Popen(target, shell=True)
                print(f"[OS CONTROL] Aplicación iniciada: {target}")
                return {
                    "success": True,
                    "action": "open_app",
                    "target": target,
                    "message": f"Aplicación '{target}' iniciada.",
                }
            except Exception as e:
                return {"success": False, "error": f"Fallo al abrir aplicación: {str(e)}"}

        return {"success": False, "error": "Acción desconocida."}


if __name__ == "__main__":
    skill = OSControlSkill()
    print(skill.ejecutar("create_folder", "prueba_desktop_test"))
