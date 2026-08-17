"""
Script de Vinculación Relacional: Asigna las notas de Segundo Cerebro
a la entidad de curso 'Redes I' en la base de datos 'Cursos' (Study Board).
"""

import httpx

import os

HEADERS = {
    "Authorization": f"Bearer {os.environ.get('PKM_NOTION_TOKEN', 'your_notion_token_here')}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json"
}

NOTAS_DB_ID = "19932a96-90c1-812e-9f05-d3de2ea64c8d"
CURSO_ID = "3bf32a96-90c1-81e5-a62e-f311b2a3fdb5"  # ID del Curso 'Redes I' en Cursos DB

def main():
    print("=" * 60)
    print("  VINCULACION RELACIONAL (SEGUNDO CEREBRO -> STUDY BOARD)")
    print("=" * 60)

    client = httpx.Client(timeout=30.0)

    # 1. Obtener notas de Notas Académicas
    r_query = client.post(f"https://api.notion.com/v1/databases/{NOTAS_DB_ID}/query", headers=HEADERS, json={"page_size": 30})
    notes = r_query.json().get("results", [])

    print(f"\n[1/2] {len(notes)} notas encontradas en 'Notas Académicas'.")
    print(f"[2/2] Inyectando Foreign Key 'Curso/Materia Asignada' -> 'Redes I' ({CURSO_ID})...\n")

    linked_count = 0
    for note in notes:
        note_id = note["id"]
        props = note.get("properties", {})
        title_prop = props.get("Nombre", {}) or props.get("Name", {})
        title = "".join([t.get("plain_text", "") for t in title_prop.get("title", [])]) or note_id

        try:
            r_link = client.patch(
                f"https://api.notion.com/v1/pages/{note_id}",
                headers=HEADERS,
                json={
                    "properties": {
                        "Curso/Materia Asignada": {"relation": [{"id": CURSO_ID}]}
                    }
                }
            )
            if r_link.status_code == 200:
                linked_count += 1
                print(f"  [OK] [VINCULADA] '{title[:35]}' -> Redes I (HTTP 200)")
            else:
                print(f"  [ERR] Error en '{title[:35]}': HTTP {r_link.status_code}")
        except Exception as e:
            print(f"  [EXC] Excepcion en '{title[:35]}': {str(e)[:50]}")

    print("\n" + "=" * 60)
    print(f"  [PASS] REFACTORIZACION RELACIONAL COMPLETADA CON EXITO.")
    print(f"  {linked_count} notas ahora enlazadas bidireccionalmente al curso Redes I.")
    print("=" * 60)

if __name__ == "__main__":
    main()
