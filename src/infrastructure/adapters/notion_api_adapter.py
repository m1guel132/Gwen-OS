"""
Driven Adapter: NotionAPIAdapter
=================================
Implementación concreta del puerto INoteRepository que interactúa
con la API REST de Notion (v2022-06-28).

Trade-off de diseño:
- Se usa httpx (async) en lugar de urllib para aprovechar el event loop
  de asyncio compartido con FastAPI/Uvicorn, evitando el bloqueo del
  hilo principal durante las llamadas de red.
"""

from typing import Optional
import httpx
import time

from ...domain.models.note import Note
from ...domain.ports.note_repository import INoteRepository
from ...domain.ports.health_checker import IHealthCheckPort, HealthStatus
from ..config.settings import settings


class NotionAPIAdapter(INoteRepository, IHealthCheckPort):
    """
    Adaptador que implementa tanto INoteRepository (para operaciones CRUD)
    como IHealthCheckPort (para sondas de salud del servicio Notion).
    """

    def __init__(self, token: str = None, database_id: str = None):
        self._token = token or settings.notion_token
        self._db_id = database_id or settings.notion_database_id
        self._base_url = "https://api.notion.com/v1"
        self._headers = {
            "Authorization": f"Bearer {self._token}",
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json",
        }

    def _extract_property(self, prop: dict) -> str:
        """Extrae valor legible de cualquier tipo de propiedad Notion."""
        ptype = prop.get("type", "")
        if ptype == "title":
            return "".join(t.get("plain_text", "") for t in prop.get("title", []))
        elif ptype == "rich_text":
            return "".join(t.get("plain_text", "") for t in prop.get("rich_text", []))
        elif ptype == "select":
            sel = prop.get("select")
            return sel.get("name", "") if sel else ""
        elif ptype == "number":
            return str(prop.get("number", 0))
        elif ptype == "date":
            d = prop.get("date")
            return d.get("start", "") if d else ""
        return ""

    def _page_to_note(self, page: dict) -> Note:
        """Convierte una página JSON de Notion a la entidad de dominio Note."""
        props = page.get("properties", {})
        title = "Sin título"
        area = "INBOX"
        priority = "Normal"
        estimated = 0

        for key, prop in props.items():
            val = self._extract_property(prop)
            kl = key.lower()
            if prop.get("type") == "title":
                title = val or title
            elif "area" in kl or "área" in kl:
                area = val or area
            elif "prioridad" in kl:
                priority = val or priority
            elif "tiempo" in kl:
                try:
                    estimated = int(val)
                except (ValueError, TypeError):
                    estimated = 0

        return Note(
            title=title,
            area=area,
            priority=priority,
            notion_id=page.get("id", ""),
            created_at=Note.__dataclass_fields__["created_at"].default_factory(),
        )

    async def fetch_all(self, filter_area: Optional[str] = None) -> list[Note]:
        body = {}
        if filter_area:
            body["filter"] = {
                "property": "Area",
                "select": {"equals": filter_area},
            }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{self._base_url}/databases/{self._db_id}/query",
                headers=self._headers,
                json=body,
            )
            resp.raise_for_status()
            data = resp.json()
            return [self._page_to_note(p) for p in data.get("results", [])]

    async def fetch_by_id(self, note_id: str) -> Optional[Note]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{self._base_url}/pages/{note_id}",
                headers=self._headers,
            )
            if resp.status_code == 200:
                return self._page_to_note(resp.json())
            return None

    async def save(self, note: Note) -> bool:
        """Crea una nueva página en la base de datos de Notion."""
        body = {
            "parent": {"database_id": self._db_id},
            "properties": {
                "Nombre": {"title": [{"text": {"content": note.title}}]},
                "Area": {"select": {"name": note.area}},
            },
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{self._base_url}/pages",
                headers=self._headers,
                json=body,
            )
            if resp.status_code != 200:
                # Retry with 'Name' if 'Nombre' wasn't recognized by the schema
                body["properties"] = {
                    "Name": {"title": [{"text": {"content": note.title}}]},
                    "Area": {"select": {"name": note.area}},
                }
                resp = await client.post(
                    f"{self._base_url}/pages",
                    headers=self._headers,
                    json=body,
                )
            return resp.status_code == 200

    async def update_metadata(self, note_id: str, area: str,
                              priority: str = "Normal") -> bool:
        body = {
            "properties": {
                "Area": {"select": {"name": area}},
            }
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.patch(
                f"{self._base_url}/pages/{note_id}",
                headers=self._headers,
                json=body,
            )
            return resp.status_code == 200

    # --- IHealthCheckPort ---
    async def check(self) -> HealthStatus:
        start = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    f"{self._base_url}/databases/{self._db_id}/query",
                    headers=self._headers,
                    json={"page_size": 1},
                )
                elapsed = (time.perf_counter() - start) * 1000
                return HealthStatus(
                    service_name="Notion API",
                    is_healthy=resp.status_code == 200,
                    latency_ms=round(elapsed, 2),
                    endpoint=f"{self._base_url}/databases/...",
                    details=f"HTTP {resp.status_code}",
                )
        except Exception as e:
            elapsed = (time.perf_counter() - start) * 1000
            return HealthStatus(
                service_name="Notion API",
                is_healthy=False,
                latency_ms=round(elapsed, 2),
                details=str(e),
            )
