"""
Habilidad Concreta: PhoneticLearningSkill (Aprendizaje Fonético Continuo)
========================================================================
Mantiene un diccionario de correcciones acústicas en `C:\\Users\\migue\\JARVIS_OS\\outputs\\phonetic_dict.json`.
Permite a Gwen registrar patrones de voz mal interpretados por el STT y corregirlos en tiempo real.
"""

import os
import sys
import json
from pathlib import Path
from typing import Any, Dict

try:
    from ..domain.ports.skill import ISkill
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
    from src.domain.ports.skill import ISkill


class PhoneticLearningSkill(ISkill):
    """Habilidad atómica para registro de patrones fonéticos del habla."""

    def __init__(self, dict_path: str = None):
        self.dict_path = Path(dict_path or r"C:\Users\migue\JARVIS_OS\outputs\phonetic_dict.json")
        self.dict_path.parent.mkdir(parents=True, exist_ok=True)
        
        if not self.dict_path.exists():
            initial_dict = {
                "escuno": "redes i",
                "bault": "Gwen",
                "buen": "Gwen",
                "bout": "Gwen",
                "b-a-u-l-t": "Gwen",
                "v-a-u-l-t": "Gwen",
                "privonacci": "fibonacci",
                "fibonashi": "fibonacci",
                "mardoun": "markdown",
            }
            self.dict_path.write_text(json.dumps(initial_dict, ensure_ascii=False, indent=4), encoding="utf-8")

    @property
    def name(self) -> str:
        return "phonetic_skill"

    @property
    def description(self) -> str:
        return (
            "Usa esta herramienta cuando el usuario te indique que entendiste o escuchaste mal una palabra "
            "o cuando dé una corrección acústica. Registra cómo lo escuchaste (mal) y cómo debería ser (bien)."
        )

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "escuchado_mal": {
                    "type": "string",
                    "description": "La palabra o expresión mal escuchada/transcrita por el STT.",
                },
                "correccion_real": {
                    "type": "string",
                    "description": "El término o concepto real correcto.",
                },
            },
            "required": ["escuchado_mal", "correccion_real"],
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        escuchado_mal = kwargs.get("escuchado_mal", "")
        correccion_real = kwargs.get("correccion_real", "")
        if not escuchado_mal or not correccion_real:
            return {"success": False, "error": "Se requieren los parámetros 'escuchado_mal' y 'correccion_real'."}
        return self.aprender_fonetica(escuchado_mal, correccion_real)

    def aprender_fonetica(self, escuchado_mal: str, correccion_real: str) -> Dict[str, Any]:
        try:
            try:
                datos = json.loads(self.dict_path.read_text(encoding="utf-8"))
            except Exception:
                datos = {}
                
            datos[escuchado_mal.lower().strip()] = correccion_real.strip()
            self.dict_path.write_text(json.dumps(datos, ensure_ascii=False, indent=4), encoding="utf-8")
            
            print(f"[GWEN ACOUSTIC] Patrón fonético registrado: '{escuchado_mal}' -> '{correccion_real}'")
            return {
                "success": True,
                "escuchado_mal": escuchado_mal,
                "correccion_real": correccion_real,
                "message": f"Patrón acústico registrado. A partir de ahora, cuando escuche '{escuchado_mal}', lo interpretaré como '{correccion_real}'.",
            }
        except Exception as e:
            return {"success": False, "error": f"Fallo al guardar patrón fonético: {str(e)}"}


if __name__ == "__main__":
    skill = PhoneticLearningSkill()
    res = skill.aprender_fonetica("mardoun", "markdown")
    print(res)
