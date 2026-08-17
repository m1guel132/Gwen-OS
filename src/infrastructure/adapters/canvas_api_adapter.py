"""
Driven Adapter: CanvasAPIAdapter (Universidad EAN)
===================================================
Adaptador de infraestructura para la ingesta directa de cursos, tareas y módulos
desde la API REST de Canvas LMS (Instructure).

Exporta la estructura académica procesada a `C:\\Users\\migue\\JARVIS_OS\\raw\\canvas_data\\`.
"""

import os
from pathlib import Path
from typing import Any, Dict, List
import httpx
import aiofiles

from ..config.settings import settings


class CanvasAPIAdapter:
    """Adaptador asíncrono para consumir la API de Canvas LMS."""

    def __init__(self, base_url: str = None, token: str = None):
        self._base_url = (base_url or settings.canvas_base_url).rstrip("/")
        self._token = token or settings.canvas_api_token
        self._output_dir = Path(r"C:\Users\migue\JARVIS_OS\raw\canvas_data")
        os.makedirs(self._output_dir, exist_ok=True)

    @property
    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/json",
        }

    async def get_active_courses(self) -> List[Dict[str, Any]]:
        """Obtiene la lista de cursos activos del estudiante."""
        if not self._token:
            return []

        url = f"{self._base_url}/api/v1/courses?enrollment_state=active"
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, headers=self._headers)
            if resp.status_code == 200:
                return resp.json()
            return []

    async def get_assignments(self, course_id: int) -> List[Dict[str, Any]]:
        """Obtiene las tareas y entregas programadas de un curso."""
        if not self._token:
            return []

        url = f"{self._base_url}/api/v1/courses/{course_id}/assignments"
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, headers=self._headers)
            if resp.status_code == 200:
                return resp.json()
            return []

    async def sync_courses_to_vault(self) -> Dict[str, Any]:
        """
        Sincroniza proactivamente todos los cursos y tareas de Canvas LMS
        hacia la bóveda local de Obsidian en formato Markdown.
        """
        if not self._token:
            return {
                "success": False,
                "error": "CANVAS_API_TOKEN no configurado en el entorno (.env).",
                "synced_courses": 0,
            }

        courses = await self.get_active_courses()
        synced_count = 0

        for course in courses:
            course_id = course.get("id")
            course_name = course.get("name", f"Curso_{course_id}")
            if not course_name:
                continue

            assignments = await self.get_assignments(course_id)
            
            # Formatear a Markdown
            md_content = f"# 📚 Canvas LMS: {course_name}\n\n"
            md_content += f"- **ID Curso:** `{course_id}`\n"
            md_content += f"- **Código:** `{course.get('course_code', 'N/A')}`\n\n"
            md_content += "## 📝 Tareas y Evaluaciones Programadas\n\n"

            if assignments:
                for assg in assignments:
                    due_at = assg.get("due_at", "Sin fecha")
                    name = assg.get("name", "Tarea sin título")
                    points = assg.get("points_possible", 0)
                    md_content += f"### 📌 {name}\n"
                    md_content += f"- **Fecha Límite:** `{due_at}`\n"
                    md_content += f"- **Puntos:** `{points}` pts\n"
                    if assg.get("description"):
                        clean_desc = assg.get("description", "").replace("<p>", "").replace("</p>", "\n")
                        md_content += f"- **Detalles:** {clean_desc[:300]}...\n\n"
            else:
                md_content += "_No hay tareas pendientes registradas en Canvas._\n"

            # Guardar archivo .md en canvas_data
            clean_filename = "".join(c for c in course_name if c.isalnum() or c in (" ", "_", "-")).rstrip()
            filepath = self._output_dir / f"canvas_{clean_filename.lower().replace(' ', '_')}.md"
            
            async with aiofiles.open(filepath, mode="w", encoding="utf-8") as f:
                await f.write(md_content)
                synced_count += 1

        return {
            "success": True,
            "total_courses": len(courses),
            "synced_files": synced_count,
            "output_directory": str(self._output_dir),
        }
