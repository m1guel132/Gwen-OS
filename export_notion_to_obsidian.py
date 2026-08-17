"""
Script ETL: Exportación de Base de Datos Notion -> Bóveda Local Obsidian (.md)
==============================================================================
Extrae notas estructuradas desde Notion API y las convierte en archivos Markdown
estáticos optimizados para ingestión RAG en NotebookLM o navegación en Obsidian.
"""

import os
import sys
import json
import urllib.request
import urllib.error
from datetime import datetime

# Configuración por defecto
NOTION_TOKEN = os.getenv("NOTION_API_KEY", "")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID", "19932a96-90c1-81ff-8019-000bc0ab57d4")
OUTPUT_DIR = r"C:\Users\migue\JARVIS_OS\raw"

def fetch_notion_pages(api_key, database_id):
    """Consulta la base de datos de Notion vía API REST."""
    url = f"https://api.notion.com/v1/databases/{database_id}/query"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }
    
    req = urllib.request.Request(url, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data.get("results", [])
    except urllib.error.HTTPError as e:
        print(f"[ERROR HTTP {e.code}] No se pudo consultar Notion: {e.read().decode('utf-8')}")
        return []
    except Exception as e:
        print(f"[ERROR] Error de conexión: {str(e)}")
        return []

def extract_property_value(prop):
    """Extrae el valor legible de cualquier propiedad de Notion."""
    prop_type = prop.get("type", "")
    if prop_type == "title":
        titles = prop.get("title", [])
        return "".join([t.get("plain_text", "") for t in titles])
    elif prop_type == "rich_text":
        texts = prop.get("rich_text", [])
        return "".join([t.get("plain_text", "") for t in texts])
    elif prop_type == "select":
        select = prop.get("select")
        return select.get("name", "") if select else ""
    elif prop_type == "multi_select":
        selects = prop.get("multi_select", [])
        return [s.get("name", "") for s in selects]
    elif prop_type == "number":
        return prop.get("number", 0)
    elif prop_type == "date":
        date_obj = prop.get("date")
        return date_obj.get("start", "") if date_obj else ""
    elif prop_type == "url":
        return prop.get("url", "")
    return ""

def sanitize_filename(filename):
    """Elimina caracteres inválidos para el sistema de archivos de Windows."""
    invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename.strip() or "nota_sin_titulo"

def convert_page_to_markdown(page):
    """Convierte una página JSON de Notion a formato Markdown con Frontmatter YAML."""
    properties = page.get("properties", {})
    
    # Extraer campos clave
    titulo = "Nota sin título"
    area = "General"
    prioridad = "Normal"
    tiempo = 0
    
    metadata_fields = {}
    
    for key, prop in properties.items():
        val = extract_property_value(prop)
        key_lower = key.lower()
        if "title" in key_lower or prop.get("type") == "title":
            titulo = val or titulo
        elif "area" in key_lower:
            area = val or area
        elif "prioridad" in key_lower:
            prioridad = val or prioridad
        elif "tiempo" in key_lower:
            tiempo = val or tiempo
        else:
            metadata_fields[key] = val

    created_time = page.get("created_time", datetime.now().isoformat())

    # Construcción de sintaxis Markdown
    md = []
    md.append("---")
    md.append(f"title: \"{titulo}\"")
    md.append(f"area: \"{area}\"")
    md.append(f"prioridad: \"{prioridad}\"")
    md.append(f"notion_id: \"{page.get('id', '')}\"")
    md.append(f"created_at: \"{created_time}\"")
    for k, v in metadata_fields.items():
        if v:
            md.append(f"{sanitize_filename(k)}: \"{v}\"")
    md.append("---")
    md.append("")
    md.append(f"# {titulo}")
    md.append("")
    md.append(f"- **Área:** #{area.replace(' ', '_')}")
    md.append(f"- **Prioridad:** {prioridad}")
    if tiempo:
        md.append(f"- **Tiempo Estimado:** {tiempo} min")
    md.append(f"- **Exportado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    md.append("")
    md.append("## Contenido de la Nota")
    md.append("_Nota sincronizada automáticamente desde Notion DB_")
    md.append("")
    
    return titulo, "\n".join(md)

def main():
    print("=" * 60)
    print("  ETL PIPELINE: NOTION DB -> OBSIDIAN VAULT (.MD)")
    print("=" * 60)
    
    api_key = NOTION_TOKEN
    database_id = NOTION_DATABASE_ID
    
    if not api_key:
        print("[!] ATENCIÓN: NOTION_API_KEY no detectada en variables de entorno.")
        api_key = input("Introduce tu Notion Internal Integration Secret: ").strip()
        if not api_key:
            print("[X] Token requerido para consultar la API. Abortando.")
            sys.exit(1)
            
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"[*] Consultando base de datos Notion ({database_id})...")
    
    pages = fetch_notion_pages(api_key, database_id)
    if not pages:
        print("[i] No se encontraron páginas o fallo la autenticación.")
        return

    print(f"[✓] Se encontraron {len(pages)} notas en Notion. Convirtiendo a Markdown...")
    
    count = 0
    for page in pages:
        titulo, md_content = convert_page_to_markdown(page)
        clean_title = sanitize_filename(titulo)
        filename = f"{clean_title}.md"
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md_content)
        
        count += 1
        print(f"  [{count}/{len(pages)}] Generado: {filename}")

    print("=" * 60)
    print(f"[SUCCESS] Exportación completada: {count} archivos .md guardados en {OUTPUT_DIR}")
    print("Listo para cargar como fuentes en NotebookLM (https://notebooklm.google.com)")

if __name__ == "__main__":
    main()
