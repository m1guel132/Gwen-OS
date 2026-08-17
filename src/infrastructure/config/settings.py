"""
Configuración centralizada del ecosistema PKM.
Utiliza pydantic-settings para resolver variables de entorno
con validación de tipos y valores por defecto seguros.
"""

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """
    Configuración inyectable en todos los adaptadores.
    Las variables se resuelven desde el entorno del sistema operativo
    con el prefijo PKM_ (ej. PKM_NOTION_TOKEN).
    """
    # Notion
    notion_token: str = Field(default="", description="Notion Internal Integration Secret")
    notion_database_id: str = Field(
        default="19932a96-90c1-81ff-8019-000bc0ab57d4",
        description="UUID de la base de datos de Notion"
    )

    # Ollama
    ollama_base_url: str = Field(
        default="http://localhost:11434",
        description="URL base del demonio Ollama"
    )
    ollama_model: str = Field(
        default="vault-os",
        description="Modelo LLM a utilizar para inferencia"
    )

    # n8n
    n8n_base_url: str = Field(
        default="http://localhost:5678",
        description="URL base de la interfaz web de n8n"
    )

    # Obsidian / Sistema de Archivos
    obsidian_vault_path: str = Field(
        default=r"C:\Users\migue\JARVIS_OS\raw",
        description="Ruta absoluta al directorio de salida de notas Markdown"
    )

    # Canvas LMS
    canvas_api_token: str = Field(default="", description="Token de acceso personal de Canvas LMS")
    canvas_base_url: str = Field(
        default="https://ean.instructure.com",
        description="URL base del servidor Canvas LMS de la Universidad EAN"
    )

    # FastAPI
    api_host: str = Field(default="0.0.0.0", description="Host del API Gateway")
    api_port: int = Field(default=8000, description="Puerto del API Gateway")

    model_config = {
        "env_prefix": "PKM_",
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }


# Singleton de configuración
settings = Settings()
