"""
Driven Adapter: VectorStoreAdapter (ChromaDB + Ollama Embeddings)
===================================================================
Adaptador de almacenamiento e indexación vectorial persistente en
`C:\\Users\\migue\\JARVIS_OS\\vector_db`.

Calcula los embeddings semánticos de 768 dimensiones utilizando el modelo
local `nomic-embed-text` de Ollama y gestiona la colección `vault_knowledge`.
"""

import os
from pathlib import Path
from typing import Any, Dict, List
import chromadb
import chromadb.utils.embedding_functions as embedding_functions


class VectorStoreAdapter:
    """Adaptador de base de datos vectorial con ChromaDB y Ollama Embeddings."""

    def __init__(self):
        self.db_path = Path(r"C:\Users\migue\JARVIS_OS\vector_db")
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=str(self.db_path))
        
        # Conexión nativa con Ollama nomic-embed-text
        self.embedding_fn = embedding_functions.OllamaEmbeddingFunction(
            url="http://localhost:11434/api/embeddings",
            model_name="nomic-embed-text"
        )
        
        self.collection = self.client.get_or_create_collection(
            name="vault_knowledge",
            embedding_function=self.embedding_fn
        )

    def index_vault(self) -> int:
        print("[VECTOR DB] Iniciando indexación semántica de la Bóveda...")
        vault_dirs = [
            Path(r"C:\Users\migue\JARVIS_OS\wiki"),
            Path(r"C:\Users\migue\JARVIS_OS\raw")
        ]
        
        docs, metadatas, ids = [], [], []
        chunk_size = 1000  # Caracteres por fragmento semántico
        
        for v_dir in vault_dirs:
            if not v_dir.exists():
                continue
            
            for filepath in v_dir.glob("*.md"):
                try:
                    content = filepath.read_text(encoding="utf-8")
                    if not content.strip():
                        continue

                    # Fragmentación semántica (Chunking)
                    chunks = [content[i:i + chunk_size] for i in range(0, len(content), chunk_size)]
                    
                    for idx, chunk in enumerate(chunks):
                        docs.append(chunk)
                        metadatas.append({"source": filepath.name, "folder": v_dir.name})
                        ids.append(f"{filepath.stem}_chunk_{idx}")
                except Exception as e:
                    print(f"[!] Error leyendo {filepath.name}: {e}")
                    
        if docs:
            # Upsert inyecta o actualiza vectores de 768 dimensiones
            self.collection.upsert(documents=docs, metadatas=metadatas, ids=ids)
            print(f"[VECTOR DB] Indexación completada: {len(docs)} fragmentos vectorizados.")
        return len(docs)

    def query_similarity(self, query_text: str, n_results: int = 3) -> str:
        """
        Búsqueda por Similitud de Coseno en espacio latente.
        Convierte la consulta en un vector y recupera los k fragmentos más cercanos.
        """
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results
            )
            
            if not results['documents'] or not results['documents'][0]:
                return "No hay información relevante en la bóveda."
                
            context_blocks = []
            for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
                context_blocks.append(f"--- FUENTE: {meta['source']} ({meta['folder']}) ---\n{doc.strip()}")
                
            return "\n\n".join(context_blocks)
        except Exception as e:
            print(f"[RAG VECTOR ERROR] {e}")
            return "ERROR: Base de datos vectorial inaccesible."


if __name__ == "__main__":
    adapter = VectorStoreAdapter()
    total = adapter.index_vault()
    print(f"Total de fragmentos procesados en ChromaDB: {total}")
