"""
Habilidad Concreta: IngestaDocumentosSkill (PyMuPDF OCR/PDF Pipeline)
======================================================================
Extrae texto crudo y estructurado desde archivos PDF ubicados en la Dropzone
`C:\\Users\\migue\\JARVIS_OS\\raw\\biblioteca_ean\\` y los consolida como nodos Markdown
en la carpeta `wiki/`.
"""

import os
import sys
from pathlib import Path
from typing import Any, Dict
import pymupdf  # PyMuPDF
import aiofiles

try:
    from ..domain.ports.skill import ISkill
except ImportError:
    # Soporte para ejecución aislada directa (python src/skills/ingesta_documentos_skill.py)
    sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
    from src.domain.ports.skill import ISkill


class IngestaDocumentosSkill(ISkill):
    """Habilidad atómica para ingesta e indexación de PDFs académicos."""

    def __init__(self, dropzone_path: str = None, wiki_path: str = None):
        self.dropzone_path = Path(dropzone_path or r"C:\Users\migue\JARVIS_OS\raw\biblioteca_ean")
        self.wiki_path = Path(wiki_path or r"C:\Users\migue\JARVIS_OS\wiki")
        
        self.dropzone_path.mkdir(parents=True, exist_ok=True)
        self.wiki_path.mkdir(parents=True, exist_ok=True)

    @property
    def name(self) -> str:
        return "ingesta_documentos"

    @property
    def description(self) -> str:
        return (
            "Habilidad para escanear y procesar documentos PDF en la Dropzone biblioteca_ean. "
            "Extrae el texto de los PDFs de Canvas/Universidad y los convierte en notas Markdown en wiki/."
        )

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["process", "list"],
                    "description": "Acción: 'process' para extraer PDFs o 'list' para ver en cola.",
                    "default": "process",
                }
            },
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action", "process")

        if action == "list":
            pdfs = [f.name for f in self.dropzone_path.glob("*.pdf")]
            return {
                "success": True,
                "action": "list",
                "total_pdfs": len(pdfs),
                "files": pdfs,
            }

        return self.ejecutar_ingesta()

    def ejecutar_ingesta(self) -> Dict[str, Any]:
        print("[ETL] Iniciando barrido de Dropzone de la Universidad EAN...")
        archivos_pdf = list(self.dropzone_path.glob("*.pdf"))
        
        if not archivos_pdf:
            print("[!] No hay archivos PDF nuevos en la Dropzone para procesar.")
            return {
                "status": "success",
                "procesados": 0,
                "message": "No hay archivos PDF nuevos en la Dropzone para procesar.",
            }

        archivos_procesados = 0
        nodos_creados = []
        
        for pdf_path in archivos_pdf:
            print(f"[OCR] Procesando: {pdf_path.name}")
            try:
                doc = pymupdf.open(pdf_path)
                texto_completo = f"# 📘 {pdf_path.stem}\n\n"
                
                for page_num, page in enumerate(doc):
                    texto_completo += f"## Página {page_num + 1}\n"
                    texto_completo += page.get_text("text") + "\n\n"
                
                doc.close()

                md_filename = f"{pdf_path.stem.replace(' ', '_')}.md"
                md_filepath = self.wiki_path / md_filename
                
                md_filepath.write_text(texto_completo, encoding="utf-8")
                archivos_procesados += 1
                nodos_creados.append(md_filename)
                print(f"  -> Guardado en: {md_filename}")
                
            except Exception as e:
                print(f"[!] Error leyendo {pdf_path.name}: {str(e)}")

        return {
            "status": "success",
            "procesados": archivos_procesados,
            "nodos_creados": nodos_creados,
            "message": f"Se procesaron e indexaron {archivos_procesados} documentos en la Wiki.",
        }


if __name__ == "__main__":
    habilidad = IngestaDocumentosSkill()
    resultado = habilidad.ejecutar_ingesta()
    print(resultado)
