"""
Caso de Uso: ExecuteSkillUseCase
=================================
Orquesta la resolución y ejecución de habilidades (Skills) a partir del catálogo
de herramientas registradas en el sistema.

Decisión de Diseño:
- Registra cualquier implementación de ISkill (Open/Closed Principle).
- Expone el catálogo completo de esquemas en `get_tool_schemas()` para
  que el API Gateway se lo entregue al LLM en formato Tool Calling.
"""

from typing import Any, Dict, List, Optional
from ..ports.skill import ISkill


class ExecuteSkillUseCase:
    """Caso de uso que administra y ejecuta el catálogo de habilidades."""

    def __init__(self, skills: List[ISkill] = None):
        self._skills: Dict[str, ISkill] = {}
        if skills:
            for s in skills:
                self.register_skill(s)

    def register_skill(self, skill: ISkill) -> None:
        """Registra una nueva habilidad en el catálogo."""
        self._skills[skill.name] = skill

    def get_tool_schemas(self) -> List[Dict[str, Any]]:
        """Retorna la lista de esquemas de herramientas en formato Ollama/OpenAI."""
        return [skill.to_tool_schema() for skill in self._skills.values()]

    async def execute(self, skill_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Busca y ejecuta la habilidad por nombre con los argumentos proporcionados.

        Args:
            skill_name: Identificador único de la habilidad (ej. 'boveda_memory').
            arguments: Diccionario de argumentos extraídos del Tool Calling del LLM.

        Returns:
            Dict de respuesta estructurado.
        """
        skill = self._skills.get(skill_name)
        if not skill:
            return {
                "success": False,
                "error": f"Habilidad '{skill_name}' no encontrada en el catálogo.",
                "available_skills": list(self._skills.keys()),
            }

        try:
            return await skill.execute(**arguments)
        except Exception as e:
            return {
                "success": False,
                "error": f"Excepción al ejecutar la habilidad '{skill_name}': {str(e)}",
            }
