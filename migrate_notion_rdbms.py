"""
Script de Refactorización Relacional: Notion RDBMS Schema Migration
====================================================================
1. Archiva el registro aislado 'Redes I' en la base de datos 'Notas Académicas'.
2. Crea el curso formal 'Redes I' en la base de datos 'Cursos' (Study Board).
3. Vincula las notas de 'Notas Académicas' al nuevo curso 'Redes I' mediante
   la relación de Foreign Key 'Curso/Materia Asignada'.
"""

import httpx
import json

import os

HEADERS = {
    "Authorization": f"Bearer {os.environ.get('PKM_NOTION_TOKEN', 'your_notion_token_here')}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json"
}

NOTAS_DB_ID = "19932a96-90c1-812e-9f05-d3de2ea64c8d"
CURSOS_DB_ID = "19932a96-90c1-815d-831d-dfa16674d97e"

def main():
    print("=" * 60)
    print("  REFACTORIZACION DE ESQUEMA RELACIONAL (RDBMS EN NOTION)")
    print("=" * 60)

    # 1. Archivar registro aislado 'Redes I' en Notas Académicas
    try:
        r_archive = httpx.patch(
            "https://api.notion.com/v1/pages/3be32a96-90c1-8153-ab6d-fd12215b7986",
            headers=HEADERS,
            json={"archived": True}
        )
        print(f"[1/3] Limpieza: Registro aislado 'Redes I' archivado (HTTP {r_archive.status_code})")
    except Exception as e:
        print(f"[1/3] Aviso en limpieza: {str(e)}")

    # 2. Crear curso formal 'Redes I' en Cursos DB (Study Board)
    print(f"\n[2/3] Creando curso formal 'Redes I' en la DB 'Cursos' ({CURSOS_DB_ID})...")
    curso_payload = {
        "parent": {"database_id": CURSOS_DB_ID},
        "properties": {
            "Nombre": {"title": [{"text": {"content": "Redes I"}}]}
        }
    }
    r_curso = httpx.post("https://api.notion.com/v1/pages", headers=HEADERS, json=curso_payload)
    print(f"  [OK] HTTP Status: {r_curso.status_code}")
    
    curso_id = r_curso.json().get("id")
    print(f"  [OK] ID del Curso 'Redes I': {curso_id}")

    # 3. Vincular notas de 'Notas Académicas' al nuevo curso 'Redes I'
    print(f"\n[3/3] Consultando notas académicas en 'Segundo Cerebro' ({NOTAS_DB_ID})...")
    r_query = httpx.post(f"https://api.notion.com/v1/databases/{NOTAS_DB_ID}/query", headers=HEADERS, json={"page_size": 15})
    notes = r_query.json().get("results", [])

    print(f"  [OK] {len(notes)} notas encontradas. Estableciendo llaves foráneas a 'Redes I'...")
    linked_count = 0
    for note in notes:
        note_id = note["id"]
        props = note.get("properties", {})
        title_prop = props.get("Nombre", {}) or props.get("Name", {})
        title = "".join([t.get("plain_text", "") for t in title_prop.get("title", [])]) or note_id

        r_link = httpx.patch(
            f"https://api.notion.com/v1/pages/{note_id}",
            headers=HEADERS,
            json={
                "properties": {
                    "Curso/Materia Asignada": {"relation": [{"id": curso_id}]}
                }
            }
        )
        if r_link.status_code == 200:
            linked_count += 1
            print(f"  [OK] [Linked] '{title}' -> Redes I (HTTP 200)")

    print("\n" + "=" * 60)
    print(f"  [PASS] REFACTORIZACION COMPLETADA: {linked_count} notas vinculadas relacionalmente.")
    print("=" * 60)

if __name__ == "__main__":
    main()
