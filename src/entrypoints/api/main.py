"""
Composition Root: Gwen OS FastAPI Application
==============================================
Punto de ensamblaje donde se resuelven todas las dependencias del sistema Gwen OS.
Instancia adaptadores concretos y los inyecta en los casos de uso (DIP).
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ...infrastructure.adapters.notion_api_adapter import NotionAPIAdapter
from ...infrastructure.adapters.obsidian_fs_adapter import ObsidianFileSystemAdapter
from ...infrastructure.adapters.ollama_local_adapter import OllamaLocalAdapter
from ...infrastructure.adapters.n8n_health_adapter import N8nHealthAdapter
from ...infrastructure.adapters.canvas_api_adapter import CanvasAPIAdapter

from ...skills.boveda_skill import BovedaSkill
from ...skills.ingesta_documentos_skill import IngestaDocumentosSkill
from ...skills.memoria_skill import MemoriaEpisodicaSkill
from ...skills.interpreter_skill import InterpreterSkill
from ...skills.os_control_skill import OSControlSkill
from ...skills.phonetic_skill import PhoneticLearningSkill
from ...skills.http_client_skill import HttpClientSkill
from ...skills.spotify_skill import SpotifySkill
from ...skills.self_evolution_skill import SelfEvolutionSkill

from ...domain.use_cases.sync_notion_to_obsidian import SyncNotionToObsidianUseCase
from ...domain.use_cases.system_health_check import SystemHealthCheckUseCase
from ...domain.use_cases.execute_skill import ExecuteSkillUseCase

from .routes.health import router as health_router, _get_health_use_case
from .routes.sync import router as sync_router, _get_sync_use_case
from .routes.skills import router as skills_router, _get_skills_use_case
from .routes.chat import router as chat_router, _get_llm_service
from .routes.canvas import router as canvas_router


# === Composition Root: Instanciación de Adaptadores y Skills ===
notion_adapter = NotionAPIAdapter()
obsidian_adapter = ObsidianFileSystemAdapter()
ollama_adapter = OllamaLocalAdapter()
n8n_adapter = N8nHealthAdapter()
canvas_adapter = CanvasAPIAdapter()

boveda_skill = BovedaSkill()
ingesta_doc_skill = IngestaDocumentosSkill()
memoria_skill = MemoriaEpisodicaSkill()
interpreter_skill = InterpreterSkill()
os_control_skill = OSControlSkill()
phonetic_skill = PhoneticLearningSkill()
http_client_skill = HttpClientSkill()
spotify_skill = SpotifySkill()
self_evolution_skill = SelfEvolutionSkill()

# === Composition Root: Inyección en Casos de Uso ===
sync_use_case = SyncNotionToObsidianUseCase(
    source_repo=notion_adapter,
    target_repo=obsidian_adapter,
    llm_service=ollama_adapter,
)

health_use_case = SystemHealthCheckUseCase(
    health_checkers=[ollama_adapter, notion_adapter, n8n_adapter]
)

skills_use_case = ExecuteSkillUseCase(
    skills=[
        boveda_skill,
        ingesta_doc_skill,
        memoria_skill,
        interpreter_skill,
        os_control_skill,
        phonetic_skill,
        http_client_skill,
        spotify_skill,
        self_evolution_skill,
    ]
)

# === FastAPI Application ===
app = FastAPI(
    title="Gwen OS Control Plane API",
    description="API Gateway del ecosistema Gwen OS Hexagonal (v2.5.0 con C++ Native Kernel, Auto-Evolución y Control de Aplicaciones Windows).",
    version="2.5.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === Dependency Injection Override ===
app.dependency_overrides[_get_health_use_case] = lambda: health_use_case
app.dependency_overrides[_get_sync_use_case] = lambda: sync_use_case
app.dependency_overrides[_get_skills_use_case] = lambda: skills_use_case
app.dependency_overrides[_get_llm_service] = lambda: ollama_adapter

# === Route Registration ===
app.include_router(health_router)
app.include_router(sync_router)
app.include_router(skills_router)
app.include_router(chat_router)
app.include_router(canvas_router)


@app.get("/", tags=["Root"])
async def root():
    return {
        "service": "Gwen OS Control Plane API",
        "version": "2.5.0",
        "architecture": "Hexagonal (Ports & Adapters)",
        "endpoints": {
            "health": "/health/",
            "ollama": "/health/ollama",
            "notion": "/health/notion",
            "n8n": "/health/n8n",
            "sync": "/api/v1/sync",
            "skills": "/api/v1/skills/",
            "chat": "/api/v1/chat/",
            "canvas_sync": "/api/v1/canvas/sync",
            "execute_self_evolution": "/api/v1/skills/execute?skill_name=self_evolution_skill",
            "docs": "/docs",
        },
    }
