"""
Habilidad Concreta: InterpreterSkill (Code Interpreter Sandbox)
================================================================
Escribe, compila y ejecuta código Python en el sistema local utilizando subprocesos
aislados en archivos temporales (Sandbox con timeout de 10s).
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict

try:
    from ..domain.ports.skill import ISkill
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
    from src.domain.ports.skill import ISkill


class InterpreterSkill(ISkill):
    """Habilidad atómica para compilación y ejecución segura de código local."""

    @property
    def name(self) -> str:
        return "interpreter_skill"

    @property
    def description(self) -> str:
        return (
            "Escribe, compila y ejecuta código fuente en Python en el sistema local y devuelve "
            "la salida de la consola (stdout) o trazas de error (stderr)."
        )

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "language": {
                    "type": "string",
                    "description": "Lenguaje de programación (ej. python).",
                    "default": "python",
                },
                "code": {
                    "type": "string",
                    "description": "Código fuente a ejecutar. IMPORTANTE: No uses marcas markdown ```, solo el código crudo.",
                },
            },
            "required": ["language", "code"],
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        language = kwargs.get("language", "python")
        code = kwargs.get("code", "")
        if not code:
            return {"success": False, "error": "Parámetro 'code' requerido."}
        return self.ejecutar(language=language, code=code)

    def ejecutar(self, language: str, code: str) -> Dict[str, Any]:
        clean_code = code.strip().replace("```python", "").replace("```py", "").replace("```", "").strip()
        
        if language.lower() not in ["python", "py"]:
            return {
                "success": False,
                "error": f"Seguridad del sistema bloquea la ejecución de {language}. Solo Python habilitado por ahora.",
            }
        
        print(f"[INTERPRETER] Compilando script en {language}...")
        script_path = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as temp_script:
                temp_script.write(clean_code)
                script_path = temp_script.name
            
            resultado = subprocess.run(
                [sys.executable, script_path],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if script_path and os.path.exists(script_path):
                os.remove(script_path)
            
            if resultado.returncode == 0:
                print("[INTERPRETER] Ejecución limpia (0).")
                return {
                    "success": True,
                    "stdout": resultado.stdout.strip(),
                    "stderr": resultado.stderr.strip(),
                    "message": f"Éxito. Salida de consola:\n{resultado.stdout.strip()}",
                }
            else:
                print("[INTERPRETER] Error de ejecución.")
                return {
                    "success": False,
                    "stdout": resultado.stdout.strip(),
                    "stderr": resultado.stderr.strip(),
                    "message": f"Error Traceback:\n{resultado.stderr.strip()}",
                }
                
        except subprocess.TimeoutExpired:
            if script_path and os.path.exists(script_path):
                os.remove(script_path)
            return {"success": False, "error": "Timeout. El código tardó más de 10s en ejecutarse."}
        except Exception as e:
            if script_path and os.path.exists(script_path):
                os.remove(script_path)
            return {"success": False, "error": f"Fallo en el motor de intérprete: {str(e)}"}


if __name__ == "__main__":
    skill = InterpreterSkill()
    res = skill.ejecutar("python", "fib = [0, 1]\nfor i in range(8):\n    fib.append(fib[-1] + fib[-2])\nprint(fib)")
    print(res)
