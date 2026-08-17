# 🌸 Gwen OS (v2.3.0) — Sistema Operativo de Inteligencia Centralizada

[![Arquitectura Hexagonal](https://img.shields.io/badge/Arquitectura-Hexagonal%20(Ports%20%26%20Adapters)-10b981?style=for-the-badge)](file:///c:/Users/migue/Desktop/Nueva%20carpeta%20(2)/src)
[![FastAPI Gateway](https://img.shields.io/badge/API%20Gateway-FastAPI%20:8000-009688?style=for-the-badge)](http://localhost:8000)
[![Ollama ReAct](https://img.shields.io/badge/LLM%20Engine-Ollama%20vault--os%208B-3b82f6?style=for-the-badge)](http://localhost:11434)
[![Streamlit HUD](https://img.shields.io/badge/HUD%20Control-Streamlit%20:8501-ff4b4b?style=for-the-badge)](http://localhost:8501)

**Gwen OS** es un ecosistema autónomo de inteligencia centralizada impulsado por la arquitectura hexagonal de **Puertos y Adaptadores**. Combina inferencia local con Ollama (Llama 3.1 8B), memoria episódica vectorial en ChromaDB (768D), telemetría Air-Gapped del sistema operativo, motor de voz bilingüe adaptativo y ejecutor de código local en Sandbox.

---

## 🏗️ Topología del Sistema (C4 Model)

```mermaid
graph TD
    classDef core fill:#0a0a0c,stroke:#10b981,stroke-width:2px,color:#d1d5db;
    classDef engine fill:#111827,stroke:#3b82f6,stroke-width:2px,color:#d1d5db;
    classDef data fill:#111827,stroke:#8b5cf6,stroke-width:2px,color:#d1d5db;
    classDef interface fill:#111827,stroke:#f59e0b,stroke-width:2px,color:#d1d5db;

    User((👤 Usuario)):::core
    Voice[🎙️ Demonio Voz Bilingüe<br>ES/EN SAPI5 + langdetect]:::interface
    HUD[🖥️ Gwen HUD Streamlit<br>localhost:8501]:::interface
    CLI[✍️ Terminal CLI<br>gwen_cli.py]:::interface
    
    API{⚡ Gwen API Gateway<br>FastAPI :8000}:::core
    
    LLM[🧠 Ollama<br>gwen-os / vault-os]:::engine
    RAG[(📐 ChromaDB<br>768 dim)]:::engine
    Skills[🛠️ ReAct Skills<br>Interpreter, OS, Phonetic, HTTP]:::engine
    
    Obsidian[📁 Bóveda Obsidian<br>JARVIS_OS]:::data
    Notion[📓 Notion DB<br>2do Cerebro]:::data
    PublicAPIs[🌐 Catálogo JSON<br>700+ Public APIs]:::data
    
    User <-->|Voz Audio| Voice
    User <-->|Visual & Chat| HUD
    User <-->|Consola Texto| CLI
    
    Voice <-->|POST /chat| API
    HUD <-->|POST /chat| API
    CLI <-->|POST /chat| API
    
    API <-->|Prompts| LLM
    API <-->|Query Vectorial| RAG
    API <-->|Ejecución| Skills
    
    RAG -.->|Indexación| Obsidian
    Skills <-->|I/O & Sandbox| Obsidian
    Skills <-->|HTTP Requests| PublicAPIs
    
    Notion -->|Sync ETL| Obsidian
```

---

## 🔥 Características Principales

### 🎙️ 1. Motor Acústico Bilingüe Adaptativo (STT / TTS)
- **STT (Faster-Whisper):** Reconocimiento de voz local en CPU (`int8`) con decodificación ágil (`beam_size=1`) y filtro de idiomas exclusivo para **Español e Inglés** (cero falsos positivos en portugués).
- **TTS Bilingüe (Pyttsx3 SAPI5 + `langdetect`):** Identifica automáticamente el idioma de respuesta de Gwen. Si detecta Inglés (`'en'`), conmuta la voz sintética a un motor nativo en inglés de Windows (SAPI5 Zira/David) sin acento hispano.

### 🗣️ 2. Aprendizaje Fonético Continuo
- **Habilidad ReAct:** [`PhoneticLearningSkill`](file:///c:/Users/migue/Desktop/Nueva%20carpeta%20(2)/src/skills/phonetic_skill.py) registra patrones mal transcritos por el STT en el archivo de memoria `phonetic_dict.json`.
- **Filtro Middleware:** Intercepta la voz transcrita antes de enviarla al LLM y corrige automáticamente las palabras mal escuchadas.

### 💻 3. Intérprete de Código Python (Sandbox)
- **Habilidad ReAct:** [`InterpreterSkill`](file:///c:/Users/migue/Desktop/Nueva%20carpeta%20(2)/src/skills/interpreter_skill.py) permite a Gwen escribir, compilar y ejecutar código Python local en un entorno aislado (`tempfile`) con límite de tiempo (timeout 10s) y captura de salida `stdout`/`stderr`.

### 🖥️ 4. Control del Sistema Operativo Windows
- **Habilidad ReAct:** [`OSControlSkill`](file:///c:/Users/migue/Desktop/Nueva%20carpeta%20(2)/src/skills/os_control_skill.py) permite crear directorios físicamente en el Escritorio (`C:\Users\migue\Desktop\`) e iniciar aplicaciones del sistema.

### 🌐 5. Directorio y Consumo de 700+ APIs Públicas Libres
- **Extractor ETL:** [`api_parser.py`](file:///c:/Users/migue/Desktop/Nueva%20carpeta%20(2)/src/infrastructure/utils/api_parser.py) parsea el repositorio `public-apis` e indexa más de 700 APIs públicas de acceso libre (`Auth=No`, `HTTPS=Yes`).
- **Navegación Autónoma:** [`HttpClientSkill`](file:///c:/Users/migue/Desktop/Nueva%20carpeta%20(2)/src/skills/http_client_skill.py) permite a Gwen buscar y consumir APIs web externas en tiempo real (clima, crypto, ciencia, datos).

### 🛡️ 6. Telemetría Air-Gapped (Zero-Network)
- **Demonio de Telemetría:** [`telemetry_daemon.py`](file:///c:/Users/migue/Desktop/Nueva%20carpeta%20(2)/src/entrypoints/background/telemetry_daemon.py) monitorea el proceso activo de Windows y calcula la carga cognitiva sin abrir sockets de red ni enviar telemetría a servidores externos.

### ⚡ 7. Optimización de Latencia y Rendimiento
- **Enrutamiento Dinámico ReAct:** Inyecta herramientas sólo cuando la consulta requiere acciones, acelerando respuestas conversacionales en más del 60%.
- **Singleton VectorStore:** Reutilización de la conexión a ChromaDB en memoria RAM.
- **Mantención de Inferencia Warm (`keep_alive="30m"`):** Evita cold-starts de Ollama en CPU.

---

## 🚀 Guía de Instalación y Despliegue Local

### 1. Prerrequisitos
- Python 3.10+ en Windows 10/11
- [Ollama](https://ollama.com/) corriendo localmente con el modelo `vault-os` o `llama3.1`
- Git

### 2. Instalación de Dependencias
```powershell
pip install -r requirements.txt
pip install langdetect pyttsx3 sounddevice soundfile keyboard faster-whisper chromadb pymupdf
```

### 3. Iniciar el API Gateway (FastAPI)
```powershell
python -m uvicorn src.entrypoints.api.main:app --host 0.0.0.0 --port 8000
```

### 4. Iniciar el HUD Interactivo (Streamlit)
```powershell
python -m streamlit run src/entrypoints/gui/app.py --server.port 8501
```

### 5. Iniciar el Demonio de Voz Bilingüe
```powershell
python src/entrypoints/background/voice_daemon.py
```

---

## 🛠️ Modos de Interacción

- **🎙️ Voz:** Presiona `Ctrl+Space` para hablar por el micrófono.
- **✍️ Web Chat:** Ingresa a `http://localhost:8501` y chatea en vivo desde el panel central.
- **✍️ Terminal CLI:** Ejecuta `python gwen_cli.py` para chatear por escrito desde PowerShell.

---

## 📜 Licencia y Autoría

Desarrollado por **Miguel Ángel Polo Castro** como arquitectura de inteligencia centralizada de alto nivel.
Licencia MIT.
