"""
ETL Parser: Public APIs Catalog Extractor
==========================================
Lee el README.md del repositorio `public-apis` en `C:\\Users\\migue\\JARVIS_OS\\raw\\public-apis\\README.md`,
utiliza expresiones regulares para extraer las tablas de APIs y compila la base de datos `available_apis.json`
filtrando únicamente las APIs con Auth='No' y HTTPS='Yes'.
"""

import re
import json
from pathlib import Path


def parse_public_apis() -> int:
    readme_path = Path(r"C:\Users\migue\JARVIS_OS\raw\public-apis\README.md")
    output_path = Path(r"C:\Users\migue\JARVIS_OS\outputs\available_apis.json")
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    if not readme_path.exists():
        print("[!] Error: El repositorio public-apis no ha sido clonado.")
        return 0

    content = readme_path.read_text(encoding="utf-8")
    
    # Formato esperado: | [Nombre](URL) | Descripción | Auth | HTTPS | CORS |
    pattern = re.compile(r'\|\s*\[([^\]]+)\]\(([^)]+)\)\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|')
    
    api_database = []
    seen_urls = set()
    
    for match in pattern.finditer(content):
        name, url, description, auth, https, cors = [m.strip() for m in match.groups()]
        
        # Filtrar solo acceso libre (Auth = No) y seguro (HTTPS = Yes)
        if auth.lower() == "no" and https.lower() == "yes":
            if url not in seen_urls:
                seen_urls.add(url)
                api_database.append({
                    "name": name,
                    "url": url,
                    "description": description,
                    "cors": cors
                })
            
    output_path.write_text(json.dumps(api_database, ensure_ascii=False, indent=4), encoding="utf-8")
    print(f"[ETL] Extracción completada. {len(api_database)} APIs públicas indexadas en {output_path}.")
    return len(api_database)


if __name__ == "__main__":
    parse_public_apis()
