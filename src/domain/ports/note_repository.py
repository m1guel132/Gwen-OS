"""
Puerto (Driven Port): INoteRepository
======================================
Contrato abstracto que define las operaciones de persistencia y consulta
sobre el almacén de notas. Cualquier sistema de almacenamiento (Notion API,
filesystem local, PostgreSQL) debe implementar esta interfaz para ser
inyectable en los Casos de Uso del dominio.

Principio SOLID aplicado:
- Interface Segregation (ISP): Este puerto solo contiene métodos de lectura
  y escritura de notas. No mezcla concerns de salud o telemetría.
- Dependency Inversion (DIP): El dominio depende de esta abstracción,
  nunca de la implementación concreta.
"""

from abc import ABC, abstractmethod
from typing import Optional

from ..models.note import Note


class INoteRepository(ABC):
    """
    Interfaz abstracta para repositorios de notas.
    Los adaptadores concretos (Notion, Obsidian FS) implementan este contrato.
    """

    @abstractmethod
    async def fetch_all(self, filter_area: Optional[str] = None) -> list[Note]:
        """
        Recupera notas del almacén, opcionalmente filtradas por área.

        Args:
            filter_area: Si se especifica, retorna solo notas cuya área
                         coincida (ej. 'INBOX' para notas sin clasificar).

        Returns:
            Lista de entidades Note del dominio.
        """
        ...

    @abstractmethod
    async def fetch_by_id(self, note_id: str) -> Optional[Note]:
        """Recupera una nota específica por su identificador."""
        ...

    @abstractmethod
    async def save(self, note: Note) -> bool:
        """
        Persiste una nota en el almacén.

        Args:
            note: Entidad de dominio Note a persistir.

        Returns:
            True si la operación fue exitosa, False en caso contrario.
        """
        ...

    @abstractmethod
    async def update_metadata(self, note_id: str, area: str,
                              priority: str = "Normal") -> bool:
        """
        Actualiza exclusivamente los metadatos de clasificación de una nota.
        Operación atómica que no modifica el contenido.

        Args:
            note_id: Identificador de la nota en el almacén.
            area: Nueva área temática clasificada por el LLM.
            priority: Prioridad actualizada.

        Returns:
            True si la actualización fue exitosa.
        """
        ...
