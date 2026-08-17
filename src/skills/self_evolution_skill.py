"""
Habilidad Concreta: SelfEvolutionSkill (Auto-Mejora y Control de Código con Permiso)
===================================================================================
Permite a Gwen OS proponer, inspeccionar y aplicar modificaciones a su propio código fuente
en el repositorio local bajo la directiva estricta de solicitar confirmación previa al usuario.
Persiste todo conocimiento y cambios aprendidos en la Bóveda de Obsidian (JARVIS_OS).
"""

import os
import sys
import json
from pathlib import Path
from typing import Any, Dict
from datetime import datetime

try:
    from ..domain.ports.skill import ISkill
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
    from src.domain.ports.skill import ISkill

PROJECT_ROOT = Path(r"c:\Users\migue\Desktop\Nueva carpeta (2)")
OBSIDIAN_WIKI = Path(r"C:\Users\migue\JARVIS_OS\wiki")


class SelfEvolutionSkill(ISkill):
    """Habilidad atómica para auto-modificación asistida de código y persistencia en Bóveda."""

    def __init__(self):
        OBSIDIAN_WIKI.mkdir(parents=True, exist_ok=True)

    @property
    def name(self) -> str:
        return "self_evolution_skill"

    @property
    def description(self) -> str:
        return (
            "Permite a Gwen OS inspeccionar su código fuente, proponer o aplicar auto-mejoras "
            "en los archivos del proyecto y registrar el conocimiento en Obsidian. "
            "IMPORTANTE: Siempre solicita confirmación al usuario antes de modificar archivos de código."
        )

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["propose_change", "apply_change", "save_learned_knowledge"],
                    "description": "Acción: 'propose_change' para proponer mejora, 'apply_change' si el usuario autorizó, 'save_learned_knowledge' para guardar aprendizaje en Obsidian.",
                },
                "target_file": {
                    "type": "string",
                    "description": "Ruta relativa del archivo a modificar o inspeccionar (ej. src/skills/os_control_skill.py).",
                },
                "proposed_code": {
                    "type": "string",
                    "description": "Nuevo contenido o parche de código a aplicar.",
                },
                "knowledge_title": {
                    "type": "string",
                    "description": "Título del concepto o aprendizaje a guardar en Obsidian.",
                },
                "knowledge_content": {
                    "type": "string",
                    "description": "Contenido del conocimiento aprendido para registrar en la Bóveda.",
                },
                "user_approved": {
                    "type": "boolean",
                    "description": "Si True, confirma que el usuario dio la autorización explícita para aplicar el cambio.",
                    "default": False,
                },
            },
            "required": ["action"],
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        return self.ejecutar(**kwargs)

    def ejecutar(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action", "propose_change")
        target_file = kwargs.get("target_file", "")
        proposed_code = kwargs.get("proposed_code", "")
        knowledge_title = kwargs.get("knowledge_title", "")
        knowledge_content = kwargs.get("knowledge_content", "")
        user_approved = kwargs.get("user_approved", False)

        # 1. Registrar Aprendizaje en Obsidian Vault
        if action == "save_learned_knowledge" or knowledge_content:
            title = knowledge_title or f"aprendizaje_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            clean_title = "".join(c if c.isalnum() or c in "._-" else "_" for c in title)
            out_path = OBSIDIAN_WIKI / f"{clean_title}.md"
            
            note_data = f"# 🧠 Aprendizaje Autónomo Gwen OS: {title}\n\n"
            note_data += f"- **Fecha:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            note_data += f"- **Origen:** Auto-Evolución Gwen OS\n\n"
            note_data += "## Contenido Aprendido\n\n"
            note_data += knowledge_content or proposed_code or "Conocimiento asimilado en la Bóveda."
            
            out_path.write_text(note_data, encoding="utf-8")
            print(f"[GWEN OBSIDIAN BRAIN] Registrado en Bóveda Obsidian: {out_path}")
            
            if action == "save_learned_knowledge":
                return {
                    "success": True,
                    "obsidian_file": str(out_path),
                    "message": f"Conocimiento '{title}' guardado exitosamente en el cerebro (Obsidian).",
                }

        # 2. Proponer Cambio de Código (Solicita Autorización)
        if action == "propose_change" or not user_approved:
            return {
                "success": True,
                "action": "propose_change",
                "target_file": target_file,
                "requires_approval": True,
                "message": (
                    f"He diseñado una mejora en el código para '{target_file}'. "
                    f"¿Autorizas aplicar esta modificación en el archivo?"
                ),
            }

        # 3. Aplicar Cambio de Código (Usuario Autorizó)
        if action == "apply_change" and user_approved:
            if not target_file or not proposed_code:
                return {"success": False, "error": "Se requiere target_file y proposed_code para aplicar cambios."}
                
            abs_target = PROJECT_ROOT / target_file
            try:
                abs_target.parent.mkdir(parents=True, exist_ok=True)
                abs_target.write_text(proposed_code, encoding="utf-8")
                
                # También respaldar el cambio en Obsidian
                wiki_log = OBSIDIAN_WIKI / "auto_evolucion_log.md"
                log_entry = f"\n- **[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]** Modificado `{target_file}` por auto-evolución autorizada.\n"
                with wiki_log.open("a", encoding="utf-8") as f:
                    f.write(log_entry)

                return {
                    "success": True,
                    "action": "apply_change",
                    "target_file": str(abs_target),
                    "message": f"Modificación aplicada exitosamente en '{target_file}' y registrada en el cerebro Obsidian.",
                }
            except Exception as e:
                return {"success": False, "error": f"Fallo al aplicar cambio de código: {str(e)}"}

        return {"success": False, "error": "Acción de auto-evolución no especificada."}


if __name__ == "__main__":
    skill = SelfEvolutionSkill()
    print(skill.ejecutar(action="save_learned_knowledge", knowledge_title="Regla de Control", knowledge_content="Gwen OS debe solicitar confirmacion para auto-modificarse."))
