"""
Habilidad Concreta: HttpClientSkill (Consumo Autónomo de APIs Públicas)
========================================================================
Permite a Gwen OS buscar en el directorio `available_apis.json` servicios de acceso libre
y consumir endpoints HTTP externos para obtener datos en tiempo real.
"""

import os
import sys
import json
import requests
from pathlib import Path
from typing import Any, Dict

try:
    from ..domain.ports.skill import ISkill
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
    from src.domain.ports.skill import ISkill


class HttpClientSkill(ISkill):
    """Habilidad atómica para consumo autónomo de APIs web públicas."""

    def __init__(self, db_path: str = None):
        self.db_path = Path(db_path or r"C:\Users\migue\JARVIS_OS\outputs\available_apis.json")
        self.api_catalog = json.loads(self.db_path.read_text(encoding="utf-8")) if self.db_path.exists() else []

    @property
    def name(self) -> str:
        return "http_client_skill"

    @property
    def description(self) -> str:
        return (
            "Busca una API pública de acceso libre en el directorio local basada en un tema "
            "(ej. 'weather', 'cats', 'jokes', 'crypto', 'dogs', 'science') y realiza una petición HTTP "
            "automática para obtener datos en tiempo real."
        )

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "Tema o categoría de la información que se busca (ej. weather, cats, jokes, crypto, dogs).",
                }
            },
            "required": ["topic"],
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        topic = kwargs.get("topic", "")
        if not topic:
            return {"success": False, "error": "Parámetro 'topic' requerido."}
        return self.ejecutar(topic=topic)

    def ejecutar(self, topic: str) -> Dict[str, Any]:
        if not self.api_catalog and self.db_path.exists():
            try:
                self.api_catalog = json.loads(self.db_path.read_text(encoding="utf-8"))
            except Exception:
                pass

        topic_clean = topic.lower().strip()
        matches = [
            api for api in self.api_catalog
            if topic_clean in api['description'].lower() or topic_clean in api['name'].lower()
        ]
        
        if not matches:
            return {
                "success": False,
                "error": f"No encontré ninguna API pública relacionada con '{topic}' en el catálogo local.",
            }
            
        target_api = matches[0]
        print(f"[GWEN NETWORK] Petición HTTP hacia: {target_api['name']} -> {target_api['url']}")
        
        try:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) GwenOS/2.3"}
            response = requests.get(target_api['url'], headers=headers, timeout=10)
            
            raw_text = response.text[:1200] + ("..." if len(response.text) > 1200 else "")
            
            return {
                "success": True,
                "api_name": target_api['name'],
                "url": target_api['url'],
                "status_code": response.status_code,
                "data": raw_text,
                "message": f"Fuente: {target_api['name']} ({target_api['url']}). Estado HTTP {response.status_code}. Datos:\n{raw_text}",
            }
            
        except Exception as e:
            return {
                "success": False,
                "api_name": target_api['name'],
                "url": target_api['url'],
                "error": f"Fallo al contactar {target_api['name']}: {str(e)}",
            }


if __name__ == "__main__":
    skill = HttpClientSkill()
    print(skill.ejecutar("cats"))
