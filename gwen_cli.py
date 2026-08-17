"""
Gwen OS - Terminal Interactive Written CLI (v2.3.0)
===================================================
Permite conversar con Gwen OS por escrito directamente en la consola/PowerShell.
"""

import sys
import httpx

API_URL = "http://localhost:8000/api/v1/chat/"

# Configurar codificación de consola en Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def run_gwen_cli():
    print("=" * 60)
    print("  🌸 GWEN OS - CONSOLA DE INTERACCIÓN POR ESCRITURA (CLI)")
    print("=" * 60)
    print("  Escribe tus preguntas o instrucciones para Gwen.")
    print("  Para salir, escribe 'salir' o 'exit'.\n")

    while True:
        try:
            prompt = input("✍️  Tú: ").strip()
            if not prompt:
                continue
            if prompt.lower() in ["salir", "exit", "quit"]:
                print("\n🌸 Gwen: ¡Hasta luego, Ingeniero!")
                break

            print("🧠 Gwen pensando...", end="\r", flush=True)

            with httpx.Client(timeout=90.0) as client:
                resp = client.post(API_URL, json={"prompt": prompt})
                if resp.status_code == 200:
                    data = resp.json()
                    response_text = data.get("response", "Instrucción procesada.")
                    tools_used = data.get("tool_calls_executed", 0)
                    
                    print(f"🌸 Gwen: {response_text}")
                    if tools_used > 0:
                        print(f"   (🛠️ Herramientas ejecutadas: {tools_used})")
                    print()
                else:
                    print(f"⚠️ Error Gateway HTTP {resp.status_code}\n")

        except KeyboardInterrupt:
            print("\n\n🌸 Gwen: Sesión CLI finalizada.")
            break
        except Exception as e:
            print(f"\n❌ Error de conexión: {str(e)}\n")

if __name__ == "__main__":
    run_gwen_cli()
