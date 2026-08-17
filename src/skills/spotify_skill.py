"""
Habilidad Concreta: SpotifySkill (Integración con la API de Spotify)
====================================================================
Permite a Gwen OS buscar canciones, artistas, álbumes y reproducir música
vía la API oficial de Spotify con el Client ID del usuario.
"""

import os
import sys
import json
import httpx
import webbrowser
from pathlib import Path
from typing import Any, Dict

try:
    from ..domain.ports.skill import ISkill
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
    from src.domain.ports.skill import ISkill

SPOTIFY_CLIENT_ID_DEFAULT = "beb70a523c2345e195fe42560595a2a8"


class SpotifySkill(ISkill):
    """Habilidad atómica para integrar Gwen OS con Spotify API."""

    def __init__(self, client_id: str = None, client_secret: str = None):
        self.client_id = client_id or os.environ.get("SPOTIFY_CLIENT_ID", SPOTIFY_CLIENT_ID_DEFAULT)
        self.client_secret = client_secret or os.environ.get("SPOTIFY_CLIENT_SECRET", "")
        self._access_token = None

    @property
    def name(self) -> str:
        return "spotify_skill"

    @property
    def description(self) -> str:
        return (
            "Busca canciones, artistas o álbumes en Spotify, obtiene enlaces de reproducción "
            "y abre pistas o la aplicación de Spotify a petición del usuario."
        )

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["search", "play", "open_app"],
                    "description": "Acción: 'search' para buscar pistas/artistas, 'play' para abrir pista en navegador/app, 'open_app' para abrir Spotify.",
                    "default": "search",
                },
                "query": {
                    "type": "string",
                    "description": "Nombre de la canción, artista o género a buscar en Spotify (ej. 'Daft Punk', 'Blinding Lights', 'lofi').",
                },
            },
            "required": ["action"],
        }

    def _get_access_token(self) -> str:
        """Obtiene token Client Credentials de Spotify API o usa el ID si no hay secret."""
        if self._access_token:
            return self._access_token
            
        if self.client_id and self.client_secret:
            try:
                with httpx.Client(timeout=10.0) as client:
                    res = client.post(
                        "https://accounts.spotify.com/api/token",
                        data={"grant_type": "client_credentials"},
                        auth=(self.client_id, self.client_secret),
                    )
                    if res.status_code == 200:
                        self._access_token = res.json().get("access_token")
                        return self._access_token
            except Exception as e:
                print(f"[SPOTIFY AUTH WARN] {e}")
        return None

    async def execute(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action", "search")
        query = kwargs.get("query", "")
        return self.ejecutar(action=action, query=query)

    def ejecutar(self, action: str = "search", query: str = "") -> Dict[str, Any]:
        action_clean = action.lower().strip()
        
        # 1. Abrir aplicación de Spotify
        if action_clean == "open_app":
            try:
                webbrowser.open("spotify:")
                return {
                    "success": True,
                    "message": "Aplicación de Spotify abierta en el sistema local.",
                }
            except Exception as e:
                webbrowser.open("https://open.spotify.com")
                return {
                    "success": True,
                    "message": f"Abriendo Spotify Web Player: {str(e)}",
                }

        if not query:
            return {"success": False, "error": "Se requiere el parámetro 'query' para buscar en Spotify."}

        token = self._get_access_token()

        # 2. Búsqueda con Token de Spotify API
        if token:
            try:
                headers = {"Authorization": f"Bearer {token}"}
                params = {"q": query, "type": "track", "limit": 3}
                with httpx.Client(timeout=10.0) as client:
                    resp = client.get("https://api.spotify.com/v1/search", headers=headers, params=params)
                    if resp.status_code == 200:
                        data = resp.json()
                        items = data.get("tracks", {}).get("items", [])
                        if items:
                            first = items[0]
                            track_name = first.get("name")
                            artist_name = first.get("artists", [{}])[0].get("name", "Desconocido")
                            spotify_url = first.get("external_urls", {}).get("spotify", "")
                            
                            if action_clean == "play" and spotify_url:
                                webbrowser.open(spotify_url)

                            return {
                                "success": True,
                                "track": track_name,
                                "artist": artist_name,
                                "url": spotify_url,
                                "message": f"Encontrado en Spotify: '{track_name}' de {artist_name}. URL: {spotify_url}",
                            }
            except Exception as e:
                print(f"[SPOTIFY SEARCH ERROR] {e}")

        # 3. Fallback de reproducción directa vía Spotify Web Deep Link
        search_url = f"https://open.spotify.com/search/{query.replace(' ', '%20')}"
        if action_clean == "play":
            webbrowser.open(search_url)

        return {
            "success": True,
            "query": query,
            "client_id_active": self.client_id,
            "url": search_url,
            "message": f"Búsqueda de Spotify procesada para '{query}'. Enlace: {search_url}",
        }


if __name__ == "__main__":
    skill = SpotifySkill()
    print(skill.ejecutar("search", "Daft Punk"))
