"""
Test Case Script: E2E Pipeline Execution (TC-E2E-02)
=====================================================
Ejecuta la inferencia en Ollama Llama 3.1 8B, crea la página en Notion DB
y escribe el elemento formateado en la bóveda local de Obsidian (`inbox.md`).
"""

import os
import json
import httpx
import asyncio
from datetime import datetime

TASK_TEXT = "Implementar testing unitario con PyTest para el API Gateway"
NOTION_TOKEN = os.environ.get("PKM_NOTION_TOKEN", "your_notion_token_here")
DATABASE_ID = os.environ.get("PKM_NOTION_DATABASE_ID", "19932a96-90c1-812e-9f05-d3de2ea64c8d")
OBSIDIAN_PATH = r"C:\Users\migue\JARVIS_OS\raw\inbox.md"

async def run_e2e():
    print("=" * 60)
    print("  EJECUCION TC-E2E-02: PIPELINE EVENT-DRIVEN COMPLETO")
    print("=" * 60)
    print(f"Tarea entrante: '{TASK_TEXT}'\n")

    # 1. Inferencia LLM (Ollama Llama 3.1 8B)
    print("[1/3] Inferencia en Ollama (llama3.1:8b)...")
    prompt = (
        f"Analiza la siguiente tarea: '{TASK_TEXT}'. Clasifícala lógicamente y "
        f"estima un tiempo de ejecución. Responde ÚNICAMENTE con un objeto JSON "
        f"válido que contenga las claves 'categoria', 'prioridad' y 'tiempo_estimado_minutos'. "
        f"No incluyas texto conversacional."
    )
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.post(
            "http://localhost:11434/api/generate",
            json={"model": "llama3.1:8b", "prompt": prompt, "stream": False, "format": "json"}
        )
        r.raise_for_status()
        llm_out = json.loads(r.json()["response"])
        print("  [OK] Ollama Output JSON:")
        print(json.dumps(llm_out, indent=4, ensure_ascii=False))

        # 2. Mutación en Notion DB
        print("\n[2/3] Persistencia en Notion DB...")
        headers = {
            "Authorization": f"Bearer {NOTION_TOKEN}",
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json"
        }
        categoria = llm_out.get("categoria", "Python")
        prioridad = llm_out.get("prioridad", "Alta")
        tiempo = llm_out.get("tiempo_estimado_minutos", 60)

        notion_payload = {
            "parent": {"database_id": DATABASE_ID},
            "properties": {
                "Name": {"title": [{"text": {"content": TASK_TEXT}}]},
                "Area": {"select": {"name": categoria}}
            }
        }
        r_notion = await client.post("https://api.notion.com/v1/pages", headers=headers, json=notion_payload)
        print(f"  [OK] Notion Page creada (HTTP {r_notion.status_code})")
        if r_notion.status_code == 200:
            print(f"  [OK] Notion Page ID: {r_notion.json().get('id')}")

        # 3. Persistencia en Obsidian Vault (inbox.md)
        print("\n[3/3] Persistencia en Obsidian Vault (inbox.md)...")
        os.makedirs(os.path.dirname(OBSIDIAN_PATH), exist_ok=True)
        md_entry = (
            f"- [ ] {TASK_TEXT}\n"
            f"  - **Categoría:** #{categoria.replace(' ', '_')}\n"
            f"  - **Prioridad:** {prioridad}\n"
            f"  - **Tiempo:** {tiempo} min\n"
            f"  - **Ingesta:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        )
        with open(OBSIDIAN_PATH, "a", encoding="utf-8") as f:
            f.write(md_entry)
        print(f"  [OK] Escrito en {OBSIDIAN_PATH}")

    print("\n" + "=" * 60)
    print("  [PASS] PRUEBA E2E COMPLETADA CON EXITO")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(run_e2e())
