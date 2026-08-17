"""
Habilidad Concreta: MemoriaEpisodicaSkill (Aprendizaje Continuo & Preferencias)
=============================================================================
Almacena y recupera preferencias de comportamiento, correcciones implícitas y reglas
conversacionales del usuario en la colección `vault_preferences` de ChromaDB.
"""

import os
import sys
import time
from pathlib import Path
from typing import Any, Dict
import chromadb
import chromadb.utils.embedding_functions as embedding_functions

try:
    from ..domain.ports.skill import ISkill
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
    from src.domain.ports.skill import ISkill


class MemoriaEpisodicaSkill(ISkill):
    """Habilidad atómica para asimilar reglas de comportamiento en ChromaDB."""

    def __init__(self, db_path: str = None):
        self.db_path = Path(db_path or r"C:\Users\migue\JARVIS_OS\vector_db")
        self.db_path.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(self.db_path))
        
        self.embedding_fn = embedding_functions.OllamaEmbeddingFunction(
            url="http://localhost:11434/api/embeddings",
            model_name="nomic-embed-text"
        )
        
        self.collection = self.client.get_or_create_collection(
            name="vault_preferences",
            embedding_function=self.embedding_fn
        )

    @property
    def name(self) -> str:
        return "memoria_skill"

    @property
    def description(self) -> str:
        return (
            "Guarda o asimila una regla de comportamiento, preferencia del usuario o corrección conversacional "
            "en la memoria episódica vectorial para personalizar respuestas futuras."
        )

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "regla": {
                    "type": "string",
                    "description": "Regla de comportamiento o corrección del usuario a guardar.",
                }
            },
            "required": ["regla"],
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        regla = kwargs.get("regla", "")
        if not regla:
            return {"success": False, "error": "Parámetro 'regla' requerido."}
        return self.guardar_preferencia(regla)

    def guardar_preferencia(self, regla: str) -> Dict[str, Any]:
        doc_id = f"pref_{int(time.time())}"
        try:
            self.collection.add(
                documents=[regla],
                metadatas=[{"timestamp": time.time()}],
                ids=[doc_id]
            )
            print(f"[MEMORIA EPISÓDICA] Preferencia asimilada: '{regla}'")
            return {
                "success": True,
                "regla_asimilada": regla,
                "doc_id": doc_id,
                "message": f"Preferencia asimilada en pesos neuronales simulados: {regla}",
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def recuperar_preferencias(self, query: str, n_results: int = 2) -> str:
        """Recupera las directivas de comportamiento más relevantes para una consulta."""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            if results and results.get("documents") and results["documents"][0]:
                return "\n".join([f"- {doc}" for doc in results["documents"][0]])
            return "Ninguna preferencia aplicable registrada."
        except Exception:
            return "Ninguna preferencia aplicable registrada."


if __name__ == "__main__":
    habilidad = MemoriaEpisodicaSkill()
    res = habilidad.guardar_preferencia("Tratar siempre al administrador como 'Ingeniero'.")
    print(res)
