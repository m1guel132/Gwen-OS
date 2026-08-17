"""
Driven Adapter: OllamaLocalAdapter
===================================
Implementación concreta del puerto ILLMService para el demonio local
de Ollama accesible en localhost:11434.

Decisión de Diseño:
- Se parametrizan los hiperparámetros de control (model, stream, format)
  desde la configuración central, permitiendo cambiar de llama3.1:8b
  a gemma4:26b sin tocar este código.
- El método classify() construye el prompt con constrained output
  (format: json) y deserializa internamente, entregando un dict limpio.
"""

import json
import time
from typing import Any

import httpx

from ...domain.ports.llm_service import ILLMService
from ...domain.ports.health_checker import IHealthCheckPort, HealthStatus
from ..config.settings import settings


class OllamaLocalAdapter(ILLMService, IHealthCheckPort):
    """
    Adaptador que implementa ILLMService para inferencia local
    e IHealthCheckPort para sondas de disponibilidad.
    """

    def __init__(self, base_url: str = None, model: str = None):
        self._base_url = base_url or settings.ollama_base_url
        self._model = model or settings.ollama_model

    async def classify(self, text: str,
                       categories: list[str]) -> dict[str, Any]:
        categories_str = ", ".join(categories)
        prompt = (
            f"Analiza el siguiente texto: '{text}'. "
            f"Clasifícalo en UNA de estas categorías: {categories_str}. "
            f"Responde ÚNICAMENTE con un JSON válido con las claves "
            f"'area', 'prioridad' (Alta/Media/Baja) y "
            f"'tiempo_estimado_minutos' (entero). "
            f"No incluyas texto conversacional."
        )

        payload = {
            "model": self._model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                f"{self._base_url}/api/generate",
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
            return json.loads(data.get("response", "{}"))

    async def generate(self, prompt: str, json_mode: bool = False, system_prompt: str = None) -> str:
        payload = {
            "model": self._model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": 100,
                "temperature": 0.1,
            }
        }
        if json_mode:
            payload["format"] = "json"
        if system_prompt:
            payload["system"] = system_prompt

        async with httpx.AsyncClient(timeout=180.0) as client:
            resp = await client.post(
                f"{self._base_url}/api/generate",
                json=payload,
            )
            resp.raise_for_status()
            return resp.json().get("response", "")

    async def is_available(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self._base_url}/api/tags")
                return resp.status_code == 200
        except Exception:
            return False

    # --- IHealthCheckPort ---
    async def check(self) -> HealthStatus:
        start = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(f"{self._base_url}/api/tags")
                elapsed = (time.perf_counter() - start) * 1000
                models = []
                if resp.status_code == 200:
                    data = resp.json()
                    models = [m["name"] for m in data.get("models", [])]

                return HealthStatus(
                    service_name="Ollama LLM",
                    is_healthy=resp.status_code == 200,
                    latency_ms=round(elapsed, 2),
                    endpoint=f"{self._base_url}/api/tags",
                    details=f"Modelos: {', '.join(models)}" if models else "Sin modelos",
                )
        except Exception as e:
            elapsed = (time.perf_counter() - start) * 1000
            return HealthStatus(
                service_name="Ollama LLM",
                is_healthy=False,
                latency_ms=round(elapsed, 2),
                details=str(e),
            )
