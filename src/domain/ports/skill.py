"""
Puerto Abstracto: ISkill
========================
Contrato base para todas las habilidades (Tools/Skills) del agente V.A.U.L.T. OS.
Cada habilidad define su nombre, descripción, esquema JSON de parámetros
para llamadas a funciones de LLM (Tool Calling) y el método de ejecución.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict


class ISkill(ABC):
    """Interfaz abstracta para habilidades atómicas del sistema."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Identificador único de la habilidad (ej. 'read_vault')."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """Descripción funcional explicativa para la selección del LLM."""
        ...

    @property
    @abstractmethod
    def parameters_schema(self) -> Dict[str, Any]:
        """Esquema JSON compatible con OpenAPI / Ollama Tool Calling."""
        ...

    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Ejecuta la habilidad con los parámetros proporcionados por el router.

        Returns:
            Dict estructurado con los resultados de la operación.
        """
        ...

    def to_tool_schema(self) -> Dict[str, Any]:
        """Convierte la habilidad al formato de llamada a funciones de Ollama/OpenAI."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters_schema,
            },
        }
