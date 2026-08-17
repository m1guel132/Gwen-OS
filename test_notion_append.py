"""
Test Case Script: Notion Block Mutation (Append Hello World)
============================================================
Valida la mutación de estado en la API de Notion añadiendo un bloque de texto
verde en negrita al final de la página 'Study Board'.

Formato de Prueba QA:
  Given: Una página válida de Notion con ID '19932a9690c18052b17fce74ffa754b4'
         y un token de integración con permisos de escritura.
  When: Se realiza un request HTTP PATCH a /v1/blocks/{id}/children.
  Then: La API de Notion responde con HTTP 200 OK y el nuevo bloque es renderizado.
"""

import os
import sys
import asyncio
import httpx

# Resolución de credenciales (entorno o argumento)
NOTION_TOKEN = os.environ.get("PKM_NOTION_TOKEN") or os.environ.get("NOTION_TOKEN") or ""
STUDY_BOARD_ID = "19932a9690c18052b17fce74ffa754b4"

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

async def append_hello_world(token: str = None) -> tuple[bool, int, str]:
    auth_token = token or NOTION_TOKEN
    if not auth_token:
        print("[QA FAIL] NOTION_TOKEN no configurado en el entorno.")
        return False, 401, "Token no proporcionado"

    headers = {**HEADERS, "Authorization": f"Bearer {auth_token}"}
    url = f"https://api.notion.com/v1/blocks/{STUDY_BOARD_ID}/children"
    
    payload = {
        "children": [
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {
                                "content": "Hello World: Implementación de la API correctamente."
                            },
                            "annotations": {
                                "bold": True,
                                "color": "green"
                            }
                        }
                    ]
                }
            }
        ]
    }
    
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            response = await client.patch(url, headers=headers, json=payload)
            if response.status_code == 200:
                print("[QA PASS] Mutación exitosa. Bloque 'Hello World' añadido a Study Board.")
                return True, 200, response.text
            else:
                print(f"[QA FAIL] Error HTTP {response.status_code}: {response.text}")
                return False, response.status_code, response.text
        except Exception as e:
            print(f"[QA ERROR] Excepción no controlada: {str(e)}")
            return False, 500, str(e)

if __name__ == "__main__":
    token_arg = sys.argv[1] if len(sys.argv) > 1 else None
    asyncio.run(append_hello_world(token_arg))
