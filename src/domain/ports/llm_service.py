"""
Puerto (Driven Port): ILLMService
=================================
Contrato abstracto para servicios de inferencia de modelos de lenguaje.
Desacopla el dominio del proveedor de IA concreto (Ollama local, OpenAI,
Anthropic, etc.).

Decisión de Diseño:
- El método `classify` retorna un diccionario tipado en lugar de un string
  crudo porque la clasificación es un objeto estructurado con múltiples
  campos. Esto fuerza al adaptador a resolver la deserialización internamente
  y entregar datos limpios al caso de uso.
- El método `generate` es genérico para prompts arbitrarios, permitiendo
  la extensión futura sin modificar la interfaz.
"""

from abc import ABC, abstractmethod
from typing import Any


class ILLMService(ABC):
    """
    Interfaz abstracta para motores de inferencia de lenguaje.
    """

    @abstractmethod
    async def classify(self, text: str,
                       categories: list[str]) -> dict[str, Any]:
        """
        Clasifica un texto en una de las categorías proporcionadas.

        Args:
            text: Cadena de texto a clasificar semánticamente.
            categories: Lista cerrada de categorías válidas.

        Returns:
            Diccionario con claves tipadas del resultado de clasificación.
            Estructura esperada: {"area": str, "prioridad": str,
                                  "tiempo_estimado_minutos": int}
        """
        ...

    @abstractmethod
    async def generate(self, prompt: str, json_mode: bool = False, system_prompt: str = None) -> str:
        """
        Genera una respuesta a un prompt arbitrario.

        Args:
            prompt: Instrucción textual para el modelo.
            json_mode: Si True, fuerza la salida en formato JSON estricto.
            system_prompt: Opcional. Anula o inyecta el System Prompt de Ollama.

        Returns:
            Respuesta generada como string (JSON si json_mode=True).
        """
        ...

    @abstractmethod
    async def is_available(self) -> bool:
        """Verifica si el servicio de inferencia está operacional."""
        ...
