"""
Script de Orquestación: Control Plane Launcher
===============================================
Arranca el API Gateway (FastAPI/Uvicorn) y el Dashboard (Streamlit)
en procesos separados.

Uso:
    python run_control_plane.py
"""

import subprocess
import sys
import time
import os

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    print("=" * 60)
    print("  PKM CONTROL PLANE - ARQUITECTURA HEXAGONAL")
    print("=" * 60)
    print()

    # Proceso 1: FastAPI API Gateway
    print("[1/2] Iniciando API Gateway (FastAPI) en http://localhost:8000 ...")
    api_proc = subprocess.Popen(
        [
            sys.executable, "-m", "uvicorn",
            "src.entrypoints.api.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload",
        ],
        cwd=PROJECT_DIR,
    )
    time.sleep(3)

    # Proceso 2: Streamlit Dashboard
    print("[2/2] Iniciando Dashboard (Streamlit) en http://localhost:8501 ...")
    gui_proc = subprocess.Popen(
        [
            sys.executable, "-m", "streamlit", "run",
            "src/entrypoints/gui/app.py",
            "--server.port", "8501",
            "--server.headless", "true",
        ],
        cwd=PROJECT_DIR,
    )

    print()
    print("=" * 60)
    print("  CONTROL PLANE ACTIVO")
    print("=" * 60)
    print()
    print("  API Gateway (Swagger UI): http://localhost:8000/docs")
    print("  Dashboard (Streamlit):    http://localhost:8501")
    print()
    print("  Presiona Ctrl+C para detener ambos servicios.")
    print()

    try:
        api_proc.wait()
    except KeyboardInterrupt:
        print("\nDeteniendo servicios...")
        api_proc.terminate()
        gui_proc.terminate()
        api_proc.wait()
        gui_proc.wait()
        print("Control Plane detenido.")


if __name__ == "__main__":
    main()
