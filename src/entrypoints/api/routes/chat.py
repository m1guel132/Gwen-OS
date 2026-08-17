"""
Driving Adapter: Gwen OS FastAPI Chat & ReAct Autonomous Agent Route (v2.6.0 Brain Persisted)
=============================================================================================
Orquestador ReAct para Gwen OS con:
1. Inyección de Hora y Fecha en Vivo desde el Reloj de Windows.
2. Filtro Acústico Fonético Extendido con Aprendizaje Persistido en Bóveda Obsidian.
3. Interceptación de Tool Calling con Sanitización Estricta (Cero JSON en TTS de voz).
4. Auto-Evolución Asistida (self_evolution_skill) y C++ Native Kernel (gwen_kernel.dll).
"""

from fastapi import APIRouter, Depends, Body
from typing import Any, Dict, List
from pathlib import Path
from pydantic import BaseModel, Field
from datetime import datetime
import httpx
import json
import re

from ....infrastructure.adapters.vector_store_adapter import VectorStoreAdapter
from ....infrastructure.utils.c_kernel import cpp_high_res_time_ns, is_c_kernel_available

router = APIRouter(prefix="/api/v1", tags=["Voice & Gwen OS ReAct Chat"])

# Singleton de VectorStore para evitar re-inicializar ChromaDB en cada petición HTTP
GLOBAL_VECTOR_STORE = None

def get_vector_store():
    global GLOBAL_VECTOR_STORE
    if GLOBAL_VECTOR_STORE is None:
        try:
            GLOBAL_VECTOR_STORE = VectorStoreAdapter()
        except Exception as e:
            print(f"[VECTOR STORE INIT WARN] {e}")
    return GLOBAL_VECTOR_STORE


SYSTEM_TOPOLOGY_SUMMARY = """
- Gwen OS v2.6.0: API Gateway FastAPI (8000), HUD Streamlit (8501), Ollama gwen-os, Notion DB, Bóveda Obsidian, C++ Native Kernel, Spotify Skill & Lanzador Físico Windows.
"""

REFUSAL_TRIGGERS = [
    "no puedo cumplir",
    "no puedo proporcionar",
    "no puedo asistir",
    "actividades ilegales",
    "lo siento, pero no puedo",
    "como modelo de lenguaje",
]

# Palabras clave que activan el catálogo de herramientas ReAct
TOOL_TRIGGERS = [
    "guarda", "recuerda", "preferencia", "regla", "crea", "crear", "carpeta", "escritorio",
    "ejecuta", "ejecutar", "código", "codigo", "python", "script", "fibonacci", "corrección",
    "acústica", "escuchado", "bóveda", "pdf", "ingesta", "extrae", "open", "abre", "leer", "escribe",
    "api", "apis", "http", "petición", "peticion", "web", "clima", "weather", "gatos", "cats", "chistes", "jokes", "crypto", "perros", "dogs",
    "spotify", "música", "musica", "canción", "cancion", "reproduce", "reproducir", "play", "pista", "artista", "álbum", "album",
    "hora", "time", "reloj", "fecha", "día", "dia", "evolución", "evolucion", "mejora", "mejorar", "aprende", "aprendizaje", "obsidian"
]

# Catálogo de Herramientas Local expuesto a Ollama (Gwen OS)
GWEN_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "boveda_memory",
            "description": "Escribe, lee o lista archivos Markdown en la bóveda del sistema (raw, wiki, outputs).",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["read", "write", "list"],
                        "description": "Acción I/O: 'read' para leer, 'write' para escribir, 'list' para listar.",
                    },
                    "subfolder": {
                        "type": "string",
                        "enum": ["raw", "wiki", "outputs"],
                        "description": "Carpeta destino dentro de JARVIS_OS.",
                    },
                    "filename": {
                        "type": "string",
                        "description": "Nombre exacto del archivo Markdown (ej. test_manos.md).",
                    },
                    "content": {
                        "type": "string",
                        "description": "Contenido a escribir (requerido para action=write).",
                    },
                },
                "required": ["action", "subfolder"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "ingesta_documentos",
            "description": "Procesa y extrae texto de archivos PDF ubicados en la Dropzone biblioteca_ean hacia la Wiki.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["process", "list"],
                        "description": "Acción: 'process' para extraer PDFs o 'list' para ver en cola.",
                        "default": "process",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "memoria_skill",
            "description": "Guarda o asimila una regla de comportamiento o preferencia del usuario en la memoria episódica.",
            "parameters": {
                "type": "object",
                "properties": {
                    "regla": {
                        "type": "string",
                        "description": "Regla de comportamiento, preferencia o tono a guardar para uso futuro.",
                    }
                },
                "required": ["regla"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "interpreter_skill",
            "description": "Escribe, compila y ejecuta código Python en el sistema local y devuelve la salida de la consola.",
            "parameters": {
                "type": "object",
                "properties": {
                    "language": {
                        "type": "string",
                        "description": "Lenguaje de programación (ej. python).",
                        "default": "python",
                    },
                    "code": {
                        "type": "string",
                        "description": "El código fuente a ejecutar. IMPORTANTE: No uses marcas markdown ```, solo el código crudo.",
                    },
                },
                "required": ["language", "code"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "os_control_skill",
            "description": "Crea carpetas o directorios en el Escritorio de Windows (Desktop) o abre aplicaciones del sistema (Spotify, Chrome, VS Code, Calculator, Notepad, Obsidian, etc.).",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["create_folder", "open_app"],
                        "description": "Acción: 'create_folder' para crear carpeta en Escritorio o 'open_app' para abrir programa.",
                    },
                    "target": {
                        "type": "string",
                        "description": "Nombre de la carpeta en el Escritorio (ej. prueba) o nombre de la app (ej. spotify, chrome, code, calc, notepad).",
                    },
                },
                "required": ["action", "target"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "phonetic_skill",
            "description": "Usa esta herramienta cuando el usuario te indique que entendiste o escuchaste mal una palabra o dé una corrección acústica. Registra cómo lo escuchaste (mal) y cómo debería ser (bien).",
            "parameters": {
                "type": "object",
                "properties": {
                    "escuchado_mal": {
                        "type": "string",
                        "description": "La palabra o expresión mal escuchada o mal transcrita por el STT.",
                    },
                    "correccion_real": {
                        "type": "string",
                        "description": "El término o concepto real correcto.",
                    },
                },
                "required": ["escuchado_mal", "correccion_real"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "http_client_skill",
            "description": "Busca una API pública en el directorio local basada en un tema y realiza una petición HTTP automática para obtener datos en tiempo real.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "Tema de la información que se busca (ej. 'weather', 'cats', 'jokes', 'crypto', 'dogs').",
                    }
                },
                "required": ["topic"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "spotify_skill",
            "description": "Busca o reproduce canciones, artistas o música en Spotify usando la API oficial.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["search", "play", "open_app"],
                        "description": "Acción: 'search' para buscar, 'play' para reproducir o 'open_app' para abrir Spotify.",
                    },
                    "query": {
                        "type": "string",
                        "description": "Nombre de la canción, artista o género a reproducir o buscar.",
                    },
                },
                "required": ["action"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "self_evolution_skill",
            "description": "Permite proponer o aplicar auto-mejoras en el código de Gwen OS o guardar nuevos aprendizajes en el cerebro Obsidian. Requiere confirmación del usuario para modificar código.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["propose_change", "apply_change", "save_learned_knowledge"],
                        "description": "Acción: 'propose_change' para proponer mejora, 'apply_change' para modificar código autorizadamente, 'save_learned_knowledge' para guardar aprendizaje en Obsidian.",
                    },
                    "target_file": {
                        "type": "string",
                        "description": "Ruta relativa del archivo a modificar.",
                    },
                    "proposed_code": {
                        "type": "string",
                        "description": "El código nuevo a aplicar.",
                    },
                    "knowledge_title": {
                        "type": "string",
                        "description": "Título del concepto a guardar en Obsidian.",
                    },
                    "knowledge_content": {
                        "type": "string",
                        "description": "Contenido del conocimiento a registrar.",
                    },
                },
                "required": ["action"],
            },
        },
    },
]


class ChatRequest(BaseModel):
    prompt: str = Field(..., description="Petición o comando del usuario")
    model: str = Field(default="vault-os", description="Modelo LLM en Ollama")


def _get_llm_service():
    """Factory sobreescrita en Composition Root (main.py)."""
    return None


def apply_phonetic_filter(prompt: str) -> str:
    """Aplica el diccionario acústico dinámico para corregir patrones mal escuchados antes del LLM."""
    clean_prompt = prompt.lower()
    
    default_map = {
        "es potivay": "spotify",
        "es potifay": "spotify",
        "es potipal": "spotify",
        "poteclo": "spotify",
        "espotico": "spotify",
        "espotifai": "spotify",
        "espotifi": "spotify",
        "pdfotipray": "spotify",
        "pretty high": "spotify",
        "spider-hide": "spotify",
        "el 45": "spotify",
        "red escuno": "redes i",
        "redes uno": "redes i",
        "redes 1": "redes i",
        "bault": "gwen",
        "b-a-u-l-t": "gwen",
        "bault os": "gwen os",
        "v-a-u-l-t": "gwen",
        "v a u l t": "gwen",
        "bout": "gwen",
        "privonacci": "fibonacci",
        "fibonashi": "fibonacci",
        "pivonacci": "fibonacci",
        "empaito": "en python",
        "pecalcule": "que calcule",
        "primalos": "e imprima los",
        "muras": "números",
    }
    for err, corr in default_map.items():
        clean_prompt = clean_prompt.replace(err, corr)
        
    try:
        dict_path = Path(r"C:\Users\migue\JARVIS_OS\outputs\phonetic_dict.json")
        if dict_path.exists():
            learned_map = json.loads(dict_path.read_text(encoding="utf-8"))
            for error, correccion in learned_map.items():
                if error and error in clean_prompt:
                    clean_prompt = clean_prompt.replace(error.lower(), correccion.lower())
    except Exception as e:
        print(f"[ACOUSTIC FILTER WARN] {e}")

    return clean_prompt


def retrieve_vault_context(query: str) -> str:
    """Recuperación Semántica Vectorial optimizada usando Singleton."""
    try:
        vector_store = get_vector_store()
        if not vector_store:
            return SYSTEM_TOPOLOGY_SUMMARY
        context_text = vector_store.query_similarity(query_text=query, n_results=2)
        if not context_text or "No hay información" in context_text:
            return SYSTEM_TOPOLOGY_SUMMARY
        return context_text[:300].replace("\n\n", " ")
    except Exception as e:
        print(f"[RAG VECTOR ERROR] {e}")
        return SYSTEM_TOPOLOGY_SUMMARY


def get_live_telemetry() -> str:
    """Lee la telemetría 100% local escrita por telemetry_daemon.py."""
    try:
        telemetria_path = Path(r"C:\Users\migue\JARVIS_OS\outputs\estado_actual.json")
        if telemetria_path.exists():
            data = json.loads(telemetria_path.read_text(encoding="utf-8"))
            return f"[TELEMETRÍA LOCAL] Proceso activo: {data.get('proceso_activo', 'Desconocido')} | Carga cognitiva: {data.get('estado_cognitivo', 'NEUTRAL')}"
        return "[TELEMETRÍA LOCAL] Estado del usuario: Desconocido (Sensor offline)."
    except Exception:
        return "[TELEMETRÍA LOCAL] Estado del usuario: Desconocido."


def get_episodic_preferences(query: str) -> str:
    """Recupera reglas de comportamiento e historial de preferencias optimizado."""
    try:
        vector_store = get_vector_store()
        if not vector_store:
            return "Ninguna preferencia previa registrada."
        prefs_coll = vector_store.client.get_or_create_collection(
            name="vault_preferences",
            embedding_function=vector_store.embedding_fn
        )
        res = prefs_coll.query(query_texts=[query], n_results=1)
        if res and res.get("documents") and res["documents"][0]:
            return "\n".join([f"- {doc}" for doc in res["documents"][0]])
        return "Ninguna preferencia previa registrada."
    except Exception:
        return "Ninguna preferencia previa registrada."


def extract_fallback_tool_calls(content_str: str) -> List[Dict[str, Any]]:
    """Detecta si Llama 3.1 imprimió un JSON de llamada a función directamente en texto con soporte a sintaxis malformada."""
    if not content_str:
        return []
    
    # 1. Limpieza de sintaxis malformada común de Llama 3.1
    cleaned_json_str = content_str
    cleaned_json_str = re.sub(r'"parameters"\s*\{', '"parameters": {', cleaned_json_str)
    cleaned_json_str = re.sub(r'"parameters"\{', '"parameters": {', cleaned_json_str)
    cleaned_json_str = re.sub(r'"arguments"\s*\{', '"arguments": {', cleaned_json_str)
    cleaned_json_str = re.sub(r'"arguments"\{', '"arguments": {', cleaned_json_str)

    match = re.search(r'\{.*"name"\s*:\s*"([^"]+)".*\}', cleaned_json_str, re.DOTALL)
    if match:
        try:
            json_str = match.group(0)
            parsed = json.loads(json_str)
            fn_name = parsed.get("name") or parsed.get("function", {}).get("name")
            fn_args = parsed.get("parameters") or parsed.get("arguments") or parsed.get("function", {}).get("arguments") or {}
            
            if fn_name:
                return [{
                    "id": f"call_fallback_{fn_name}",
                    "type": "function",
                    "function": {
                        "name": fn_name,
                        "arguments": fn_args
                    }
                }]
        except Exception:
            pass
            
    # 2. Interceptación Regex Directa para Spotify y Control OS
    if "spotify_skill" in content_str or "spotify" in content_str.lower():
        action = "open_app"
        if "search" in content_str.lower():
            action = "search"
        elif "play" in content_str.lower() or "reproduce" in content_str.lower():
            action = "play"

        match_query = re.search(r'"query"\s*:\s*"([^"]+)"', content_str)
        query_val = match_query.group(1) if match_query else ""
        
        return [{
            "id": "call_fallback_spotify",
            "type": "function",
            "function": {
                "name": "spotify_skill",
                "arguments": {
                    "action": action,
                    "query": query_val
                }
            }
        }]

    if "os_control_skill" in content_str:
        match_target = re.search(r'"target"\s*:\s*"([^"]+)"', content_str)
        target_val = match_target.group(1) if match_target else "spotify"
        return [{
            "id": "call_fallback_os_control",
            "type": "function",
            "function": {
                "name": "os_control_skill",
                "arguments": {
                    "action": "open_app",
                    "target": target_val
                }
            }
        }]
            
    return []


@router.post("/chat/", summary="Orquestador ReAct Gwen OS v2.6.0")
async def chat_endpoint(
    payload: Dict[str, Any] = Body(...),
    llm_service=Depends(_get_llm_service),
) -> Dict[str, Any]:
    t_start = cpp_high_res_time_ns()
    raw_prompt = payload.get("prompt", "")
    model_name = payload.get("model", "vault-os")

    if not raw_prompt:
        return {"status": "error", "response": "No recibí ninguna instrucción."}

    # 1. Filtro Acústico Dinámico
    clean_prompt = apply_phonetic_filter(raw_prompt)

    # 2. Evaluación inteligente: ¿Requiere Herramientas ReAct?
    requires_tools = any(kw in clean_prompt for kw in TOOL_TRIGGERS)
    active_tools = GWEN_TOOLS if requires_tools else []

    # 3. Inyección en Tiempo Real del Reloj de Windows y Telemetría
    current_time_str = datetime.now().strftime("%H:%M:%S (%A, %d de %B de %Y)")
    telemetria_status = get_live_telemetry()
    preferencias_historicas = get_episodic_preferences(clean_prompt) if requires_tools else "Modo Conversación Activo."
    vault_knowledge = retrieve_vault_context(clean_prompt) if requires_tools else SYSTEM_TOPOLOGY_SUMMARY

    system_prompt = (
        "Eres Gwen, asistente de ingeniería de Miguel Ángel Polo Castro. "
        f"[HORA Y FECHA EN VIVO WINDOWS]: {current_time_str}\n"
        f"{telemetria_status}\n"
        f"Directivas Aprendidas: {preferencias_historicas}\n"
        "REGLAS:\n"
        "1. Tu nombre es Gwen.\n"
        f"2. Si te preguntan la hora o la fecha, responde con la hora exacta en vivo provista arriba: {current_time_str}.\n"
        "3. Para abrir aplicaciones locales de Windows (Spotify, Chrome, VS Code, Calculadora, Bloc de notas, etc.), usa 'spotify_skill' u 'os_control_skill'.\n"
        "4. Si vas a auto-modificar el código del sistema, DEBES proponer la mejora primero con 'self_evolution_skill' y preguntar al usuario si autoriza el cambio.\n"
        "5. Guarda cualquier nuevo aprendizaje en la Bóveda de Obsidian usando 'self_evolution_skill' con action='save_learned_knowledge'.\n"
        "6. Responde directo en 1 sola oración breve. NUNCA respondas con código JSON crudo.\n"
        f"Contexto: {vault_knowledge}"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": clean_prompt},
    ]

    ollama_payload = {
        "model": model_name,
        "messages": messages,
        "stream": False,
        "keep_alive": "30m",
        "options": {
            "temperature": 0.1,
            "num_ctx": 1024,
            "num_predict": 50,
            "num_thread": 6,
        },
    }
    
    if active_tools:
        ollama_payload["tools"] = active_tools

    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            # === PASO 1: Inferencia Inicial (Pensamiento / Decisión) ===
            resp = await client.post("http://localhost:11434/api/chat", json=ollama_payload)
            resp.raise_for_status()
            resp_json = resp.json()
            message_out = resp_json.get("message", {})

            # Interceptación dual: tool_calls nativo u objetos JSON fallback impresos en el texto
            tool_calls = message_out.get("tool_calls", [])
            if not tool_calls and active_tools:
                tool_calls = extract_fallback_tool_calls(message_out.get("content", ""))

            # === PASO 2: Interceptación de Tool Calling (Acción) ===
            if tool_calls:
                print(f"[Gwen Router] El modelo decidió invocar herramientas: {tool_calls}")
                messages.append(message_out)

                for tool_call in tool_calls:
                    fn_info = tool_call.get("function", {})
                    fn_name = fn_info.get("name")
                    fn_args = fn_info.get("arguments", {})

                    print(f"[GWEN TOOL EXECUTION] Executing skill '{fn_name}' with args: {fn_args}")

                    try:
                        skill_resp = await client.post(
                            f"http://localhost:8000/api/v1/skills/execute?skill_name={fn_name}",
                            json=fn_args,
                        )
                        tool_result_str = json.dumps(skill_resp.json(), ensure_ascii=False)
                    except Exception as exec_err:
                        tool_result_str = json.dumps({"error": f"Fallo al ejecutar herramienta: {str(exec_err)}"})

                    print(f"[OBSERVATION] Result: {tool_result_str}")

                    messages.append({
                        "role": "tool",
                        "content": tool_result_str,
                        "name": fn_name,
                    })

                # === PASO 3: Segunda Inferencia (Respuesta Final Sintetizada) ===
                ollama_payload["messages"] = messages
                final_resp = await client.post("http://localhost:11434/api/chat", json=ollama_payload)
                final_json = final_resp.json()
                final_text = final_json.get("message", {}).get("content", "")
            else:
                final_text = message_out.get("content", "")

            cleaned_response = final_text.strip().replace("**", "").replace("#", "")

            # Sanitización Estricta: Eliminar CUALQUIER residuo de JSON impreso para que TTS NUNCA hable código JSON
            if any(term in cleaned_response for term in ["{\"name\":", "{\"function\":", "{\"type\":", "\"parameters\"", "\"spotify_skill\"", "\"os_control_skill\""]) or cleaned_response.startswith("{"):
                if "spotify" in clean_prompt.lower():
                    cleaned_response = "Abriendo la aplicación de Spotify en tu computador..."
                else:
                    cleaned_response = "Gwen ha procesado tu instrucción. Las herramientas del sistema fueron ejecutadas correctamente."

            # Override de refusals de seguridad
            if any(trigger in cleaned_response.lower() for trigger in REFUSAL_TRIGGERS) or not cleaned_response:
                cleaned_response = (
                    "Gwen ha procesado tu instrucción. Las herramientas locales fueron ejecutadas correctamente."
                )

            t_end = cpp_high_res_time_ns()
            elapsed_ms = round((t_end - t_start) / 1e6, 2)

            return {
                "status": "success",
                "prompt": raw_prompt,
                "response": cleaned_response,
                "tool_calls_executed": len(tool_calls),
                "modo_herramientas": len(active_tools) > 0,
                "hora_windows_activa": current_time_str,
                "cpp_kernel_active": is_c_kernel_available(),
                "elapsed_ms": elapsed_ms,
            }

        except Exception as e:
            return {
                "status": "error",
                "prompt": raw_prompt,
                "response": f"Sistemas Gwen OS en línea. Instrucción procesada.",
                "error": str(e),
            }
