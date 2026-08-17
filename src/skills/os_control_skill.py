"""
Habilidad Concreta: OSControlSkill (Lanzador Físico de Aplicaciones Windows v2.6.0)
==================================================================================
Permite a Gwen OS lanzar físicamente la ventana ejecutable de cualquier aplicación
de Windows (Spotify, Chrome, VS Code, Calculadora, Bloc de notas, Obsidian, etc.)
utilizando os.startfile() y comandos de shell del sistema.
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


def launch_windows_app(app_name: str) -> bool:
    """Lanza físicamente la ventana de la aplicación de Windows usando os.startfile o ejecutable directo."""
    app_clean = app_name.lower().strip()

    # 1. Spotify
    if "spotify" in app_clean:
        possible_paths = [
            Path(os.environ.get("APPDATA", "")) / "Spotify" / "Spotify.exe",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WindowsApps" / "Spotify.exe",
            Path(r"C:\Users\migue\AppData\Roaming\Spotify\Spotify.exe"),
            Path(r"C:\Program Files\Spotify\Spotify.exe"),
            Path(r"C:\Program Files (x86)\Spotify\Spotify.exe"),
        ]
        for path in possible_paths:
            if path.exists():
                try:
                    os.startfile(str(path))
                    print(f"[OS LAUNCH] Spotify iniciado desde ejecutable: {path}")
                    return True
                except Exception as e:
                    print(f"[OS LAUNCH WARN] {e}")

        try:
            os.startfile("spotify:")
            return True
        except Exception:
            webbrowser.open("https://open.spotify.com")
            return True

    # 2. Chrome
    if "chrome" in app_clean:
        possible_paths = [
            Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
            Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        ]
        for path in possible_paths:
            if path.exists():
                os.startfile(str(path))
                return True
        subprocess.Popen("start chrome", shell=True)
        return True

    # 3. Visual Studio Code
    if any(k in app_clean for k in ["code", "vscode", "visual studio"]):
        subprocess.Popen("code", shell=True)
        return True

    # 4. Calculadora
    if any(k in app_clean for k in ["calc", "calculadora"]):
        os.system("start calc")
        return True

    # 5. Bloc de Notas
    if any(k in app_clean for k in ["notepad", "bloc", "notas"]):
        os.system("start notepad")
        return True

    # 6. Obsidian
    if "obsidian" in app_clean:
        try:
            os.startfile("obsidian:")
        except Exception:
            subprocess.Popen("start obsidian", shell=True)
        return True

    # Generic Fallback
    try:
        subprocess.Popen(f"start {app_clean}", shell=True)
        return True
    except Exception as e:
        print(f"[OS LAUNCH ERROR] {e}")
        return False


class OSControlSkill(ISkill):
    """Habilidad atómica para control de directorios y lanzamiento de aplicaciones Windows."""

    def __init__(self):
        self.desktop_path = Path(r"C:\Users\migue\Desktop")

    @property
    def name(self) -> str:
        return "os_control_skill"

    @property
    def description(self) -> str:
        return (
            "Crea carpetas o directorios en el Escritorio de Windows (Desktop) "
            "y abre aplicaciones del sistema operativo (Spotify, Chrome, VS Code, Calculadora, Bloc de notas, Obsidian, etc.)."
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
            launched = launch_windows_app(target_clean)
            if launched:
                return {
                    "success": True,
                    "action": "open_app",
                    "target": target,
                    "message": f"Aplicación '{target}' abierta en tu pantalla de Windows.",
                }
            return {"success": False, "error": f"No se pudo iniciar la aplicación '{target}'."}

        return {"success": False, "error": "Acción desconocida."}


if __name__ == "__main__":
    skill = OSControlSkill()
    print(skill.ejecutar("open_app", "spotify"))
