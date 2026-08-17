"""
V.A.U.L.T. OS - Demonio de Telemetría Seguro (Air-Gapped OS Sensor)
====================================================================
Monitorea la ventana activa del sistema operativo Windows y clasifica el estado de
carga cognitiva del usuario en tiempo real.

Garantía de Seguridad:
- Operación 100% Localhost (Zero-Network).
- No abre puertos de red ni realiza llamadas externas HTTP/REST.
- Persistencia exclusiva en disco local: `C:\\Users\\migue\\JARVIS_OS\\outputs\\estado_actual.json`.
"""

import time
import json
import psutil
import win32gui
import win32process
from pathlib import Path

ESTADO_GLOBAL_PATH = Path(r"C:\Users\migue\JARVIS_OS\outputs\estado_actual.json")
ESTADO_GLOBAL_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_active_window_process() -> str:
    """Captura el nombre del proceso ejecutado en la ventana en primer plano de Windows."""
    try:
        hwnd = win32gui.GetForegroundWindow()
        if not hwnd:
            return "Unknown"
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        process = psutil.Process(pid)
        return process.name()
    except Exception:
        return "Unknown"


def clasificar_actividad(proceso: str) -> str:
    """Clasifica la carga cognitiva del usuario según el proceso activo."""
    proceso_lower = proceso.lower()
    if any(app in proceso_lower for app in ["code.exe", "java", "python", "matlab.exe", "idea64.exe", "powershell.exe"]):
        return "ALTA_CARGA_COGNITIVA (Desarrollo/Ingeniería)"
    elif any(app in proceso_lower for app in ["notion.exe", "obsidian.exe", "canvas", "chrome.exe"]):
        return "CARGA_MEDIA (Gestión de Conocimiento)"
    elif any(app in proceso_lower for app in ["league", "roblox", "steam", "discord.exe"]):
        return "OCIO (Gaming/Social)"
    return "NEUTRAL"


def telemetry_loop():
    print("=" * 65)
    print("  V.A.U.L.T. OS - SENSOR DE TELEMETRÍA LOCAL (AIR-GAPPED)")
    print("=" * 65)
    print("[TELEMETRÍA] Sensor de estado iniciado. Operación 100% local sin red.")
    print(f"[SALIDA] Actualizando: {ESTADO_GLOBAL_PATH}\n")

    while True:
        try:
            proceso = get_active_window_process()
            estado = clasificar_actividad(proceso)
            
            datos = {
                "timestamp": time.time(),
                "proceso_activo": proceso,
                "estado_cognitivo": estado
            }
            
            ESTADO_GLOBAL_PATH.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
            time.sleep(10)
        except KeyboardInterrupt:
            print("\nDeteniendo demonio de telemetría...")
            break
        except Exception as e:
            print(f"[!] Error en sensor de telemetría: {str(e)}")
            time.sleep(10)


if __name__ == "__main__":
    telemetry_loop()
