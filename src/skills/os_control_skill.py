"""
Habilidad Concreta: OSControlSkill (Manipulación del Entorno Windows v2.5.0)
=============================================================================
Permite a Gwen OS crear directorios en el Escritorio (Desktop), abrir cualquier
aplicación del sistema operativo Windows y controlar programas locales.
"""

import os
import sys
import subprocess
import webbrowser
from pathlib import Path
from typing import Any, Dict

try:
    from ..domain.ports.skill import ISkill
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
    from src.domain.ports.skill import ISkill

APP_MAP = {
    "spotify": "start spotify:",
    "code": "code",
    "vscode": "code",
    "visual studio code": "code",
    "chrome": "start chrome",
    "google chrome": "start chrome",
    "calculator": "calc",
    "calculadora": "calc",
    "notepad": "notepad",
    "bloc de notas": "notepad",
    "obsidian": "start obsidian:",
    "discord": "start discord:",
    "terminal": "start wt",
    "cmd": "start cmd",
    "powershell": "start powershell",
    "edge": "start msedge",
    "explorer": "explorer",
    "escritorio": "explorer C:\\Users\\migue\\Desktop",
}


class OSControlSkill(ISkill):
    """Habilidad atómica para control de directorios y aplicaciones de Windows."""

    def __init__(self):
        self.desktop_path = Path(r"C:\Users\migue\Desktop")

    @property
    def name(self) -> str:
        return "os_control_skill"

    @property
    def description(self) -> str:
        return (
            "Crea carpetas o directorios en el Escritorio de Windows (Desktop) "
            "y abre aplicaciones del sistema operativo (Spotify, Chrome, VS Code, Calculadora, Bloc de notas, Discord, etc.)."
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
                    "description": "Nombre de la carpeta a crear (ej. prueba) o aplicación a abrir (ej. spotify, chrome, code, calc, notepad).",
                },
            },
            "required": ["action", "target"],
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action", "create_folder")
        target = kwargs.get("target", "prueba")
        return self.ejecutar(action=action, target=target)

    def ejecutar(self, action: str, target: str) -> Dict[str, Any]:
        action_clean = action.lower().strip()
        target_clean = target.lower().strip()

        if action_clean == "create_folder":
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

        elif action_clean == "open_app":
            try:
                if target_clean in APP_MAP:
                    cmd = APP_MAP[target_clean]
                else:
                    cmd = f"start {target}"

                subprocess.Popen(cmd, shell=True)
                print(f"[OS CONTROL] Aplicación iniciada con comando: {cmd}")
                return {
                    "success": True,
                    "action": "open_app",
                    "target": target,
                    "message": f"Aplicación '{target}' iniciada exitosamente en Windows.",
                }
            except Exception as e:
                return {"success": False, "error": f"Fallo al abrir aplicación '{target}': {str(e)}"}

        return {"success": False, "error": "Acción desconocida."}


if __name__ == "__main__":
    skill = OSControlSkill()
    print(skill.ejecutar("open_app", "spotify"))
