"""
Gwen OS - HUD Centralizado (Head-Up Display) v2.3.0
===================================================
Driving Adapter de presentación refactorizado como pantalla única oscura
estilo terminal hacker para Gwen OS. Incluye Consola de Escritura en Vivo (Chat)
y monitoreo del Demonio de Voz Bilingüe.
"""

import streamlit as st
import requests
import datetime
from pathlib import Path

# 1. Configuración del Viewport (Debe ser la primera directiva)
st.set_page_config(page_title="Gwen OS", layout="wide", initial_sidebar_state="collapsed")

# 2. Inyección de CSS para forzar el paradigma HUD
def inject_custom_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@300;400;600&display=swap');
        
        /* Reset de márgenes y fondo oscuro */
        .stApp {
            background-color: #0a0a0c;
            color: #d1d5db;
            font-family: 'Fira Code', monospace;
        }
        
        /* Ocultar elementos nativos de Streamlit */
        header {visibility: hidden;}
        footer {visibility: hidden;}
        
        /* Contenedor principal sin padding */
        .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
            padding-left: 2rem;
            padding-right: 2rem;
            max-width: 100%;
        }
        
        /* Estilos de tipografía HUD */
        h1, h2, h3 {
            color: #10b981 !important; /* Verde Terminal */
            font-family: 'Fira Code', monospace !important;
            text-transform: uppercase;
            letter-spacing: 2px;
        }
        
        p, span, div {
            font-size: 0.85rem;
        }
        
        /* Botones estilo terminal */
        .stButton>button {
            background-color: transparent;
            border: 1px solid #374151;
            color: #10b981;
            font-family: 'Fira Code', monospace;
            width: 100%;
            text-align: left;
            transition: all 0.2s ease-in-out;
        }
        .stButton>button:hover {
            border-color: #10b981;
            color: #0a0a0c;
            background-color: #10b981;
        }
        
        /* Estilo de la caja de chat */
        .stChatMessage {
            background-color: #111827;
            border: 1px solid #1f2937;
            border-radius: 6px;
            margin-bottom: 8px;
        }
        
        /* Divisores */
        hr {
            border-color: #1f2937;
        }
        </style>
    """, unsafe_allow_html=True)

# 3. Funciones de Petición al API Gateway
def get_system_vitals():
    try:
        response = requests.get("http://localhost:8000/health/", timeout=5)
        if response.status_code == 200:
            return response.json()
        return {"status": "DEGRADED", "avg_latency_ms": 0, "services": []}
    except:
        return {"status": "OFFLINE", "avg_latency_ms": 0, "services": []}

def get_vault_stats():
    vault_dirs = [
        Path(r"C:\Users\migue\JARVIS_OS\raw"),
        Path(r"C:\Users\migue\JARVIS_OS\wiki"),
        Path(r"C:\Users\migue\JARVIS_OS\outputs"),
    ]
    file_count = 0
    total_size = 0
    for v_dir in vault_dirs:
        if v_dir.exists():
            for f in v_dir.glob("*.md"):
                file_count += 1
                total_size += f.stat().st_size
    return file_count, total_size

def send_chat_prompt(prompt: str):
    """Envía un prompt escrito al API Gateway de Gwen OS."""
    try:
        response = requests.post("http://localhost:8000/api/v1/chat/", json={"prompt": prompt}, timeout=90)
        if response.status_code == 200:
            return response.json()
        return {"status": "error", "response": f"Error Gateway HTTP {response.status_code}"}
    except Exception as e:
        return {"status": "error", "response": f"Fallo de conexión al Gateway: {str(e)}"}

# 4. Renderizado del Árbol de Componentes (DOM)
def render_hud():
    inject_custom_css()
    
    # Inicializar historial de chat de escritura en session_state
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hola Miguel Ángel, soy Gwen OS. ¿Prefieres interactuar por voz o por texto escrito?"}
        ]
    
    # Cabecera
    st.markdown("<h1>GWEN OS</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #6b7280; font-size: 0.75rem; letter-spacing: 3px;'>INTELIGENCIA CENTRALIZADA · DUAL-MODE HUD (VOZ & ESCRITURA v2.3.0)</p>", unsafe_allow_html=True)
    st.markdown("<hr/>", unsafe_allow_html=True)
    
    # Grilla de 3 Columnas
    col_left, col_center, col_right = st.columns([1, 2, 1], gap="large")
    
    # --- COLUMNA IZQUIERDA: VITALES Y DIRECTIVAS ---
    with col_left:
        st.markdown("### VITALES DEL SISTEMA")
        vitals = get_system_vitals()
        
        st.metric(label="LATENCIA GLOBAL", value=f"{round(vitals.get('avg_latency_ms', 0), 1)} ms")
        
        st.markdown("<br/>", unsafe_allow_html=True)
        st.markdown("<p style='color:#6b7280;'>NÚCLEOS ACTIVOS</p>", unsafe_allow_html=True)
        
        services = vitals.get("services", [])
        if isinstance(services, list):
            for svc in services:
                status_color = "#10b981" if svc.get("healthy", False) else "#ef4444"
                name = svc.get("name", "Desconocido").upper()
                latency = round(svc.get("latency_ms", 0), 1)
                st.markdown(f"<span style='color:{status_color};'>■</span> {name} ({latency}ms)", unsafe_allow_html=True)
        
        st.markdown("<hr/>", unsafe_allow_html=True)
        st.markdown("### MODOS DE INTERACCIÓN")
        st.markdown("""
        > 🎙️ **MODO VOZ (Push-to-Talk):**
        > Mantén presionado `Ctrl+Space` en tu micrófono.
        >
        > ✍️ **MODO ESCRITURA (Chat Texto):**
        > Escribe directamente en la consola central abajo.
        """)

    # --- COLUMNA CENTRAL: CONSOLA DE ESCRITURA Y TOPOLOGÍA ---
    with col_center:
        st.markdown("### 💬 CONSOLA DE ESCRITURA (CHAT EN VIVO)")
        
        # Renderizar historial de mensajes
        chat_container = st.container(height=280)
        with chat_container:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
        
        # Entrada de texto escrita
        if user_prompt := st.chat_input("✍️ Escribe tu instrucción o consulta para Gwen..."):
            st.session_state.messages.append({"role": "user", "content": user_prompt})
            with chat_container:
                with st.chat_message("user"):
                    st.markdown(user_prompt)
            
            with st.spinner("🧠 Gwen procesando instrucción..."):
                res = send_chat_prompt(user_prompt)
                response_text = res.get("response", "Instrucción procesada.")
                tools_used = res.get("tool_calls_executed", 0)
                
                if tools_used > 0:
                    response_text += f"\n\n*(🛠️ Herramientas ejecutadas: {tools_used})*"
                
                st.session_state.messages.append({"role": "assistant", "content": response_text})
                with chat_container:
                    with st.chat_message("assistant"):
                        st.markdown(response_text)
        
        st.markdown("<hr/>", unsafe_allow_html=True)
        st.markdown("### 📐 TOPOLOGÍA DE ARQUITECTURA")
        
        diagrama_arquitectura = """
        ```mermaid
        graph TD
            classDef core fill:#0a0a0c,stroke:#10b981,stroke-width:2px,color:#d1d5db;
            classDef engine fill:#111827,stroke:#3b82f6,stroke-width:2px,color:#d1d5db;
            classDef data fill:#111827,stroke:#8b5cf6,stroke-width:2px,color:#d1d5db;
            classDef interface fill:#111827,stroke:#f59e0b,stroke-width:2px,color:#d1d5db;

            User((👤 Usuario)):::core
            Voice[🎙️ Demonio Voz Bilingüe<br>Ctrl+Space]:::interface
            HUD[✍️ Consola Escritura HUD<br>localhost:8501]:::interface
            
            API{⚡ Gwen API Gateway<br>FastAPI :8000}:::core
            
            LLM[🧠 Ollama<br>gwen-os / vault-os]:::engine
            RAG[(📐 ChromaDB<br>768 dim)]:::engine
            Skills[🛠️ ReAct Skills<br>Phonetic, Interpreter, OS]:::engine
            
            Obsidian[📁 Bóveda<br>JARVIS_OS]:::data
            
            User <-->|Voz Audio| Voice
            User <-->|Escritura Texto| HUD
            
            Voice <-->|POST /chat| API
            HUD <-->|POST /chat| API
            
            API <-->|Prompts| LLM
            API <-->|Query Vectorial| RAG
            API <-->|Ejecución| Skills
            
            RAG -.->|Indexación| Obsidian
            Skills <-->|I/O & Sandbox| Obsidian
        ```
        """
        st.markdown(diagrama_arquitectura)

    # --- COLUMNA DERECHA: RELOJ, COMANDOS Y ESTADO DE VOZ ---
    with col_right:
        now = datetime.datetime.now()
        st.markdown(f"<h2 style='text-align: right; font-size: 2.5rem; margin-bottom: 0;'>{now.strftime('%H:%M.%S')}</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: right; color: #6b7280; font-size: 0.7rem;'>HORA DEL SISTEMA (GWEN OS)</p>", unsafe_allow_html=True)
        
        st.markdown("<hr/>", unsafe_allow_html=True)
        st.markdown("### PANEL DE COMANDOS")
        
        if st.button("• BORRAR HISTORIAL CHAT"):
            st.session_state.messages = [
                {"role": "assistant", "content": "Historial limpiado. Listo para continuar."}
            ]
            st.rerun()

        if st.button("• PROBAR APRENDIZAJE FONÉTICO"):
            try:
                resp = requests.post(
                    "http://localhost:8000/api/v1/skills/execute?skill_name=phonetic_skill",
                    json={"escuchado_mal": "mardoun", "correccion_real": "markdown"},
                    timeout=15
                )
                if resp.status_code == 200:
                    out = resp.json().get("message", "Patrón acústico registrado")
                    st.toast(f"{out}", icon="🗣️")
                else:
                    st.toast(f"Error Fonético HTTP {resp.status_code}", icon="⚠️")
            except Exception as e:
                st.toast(f"Fallo de Fonética: {str(e)}", icon="❌")

        if st.button("• PROBAR INTÉRPRETE DE CÓDIGO"):
            try:
                resp = requests.post(
                    "http://localhost:8000/api/v1/skills/execute?skill_name=interpreter_skill",
                    json={"language": "python", "code": "print('Gwen OS Code Interpreter: 100% OK')"},
                    timeout=15
                )
                if resp.status_code == 200:
                    out = resp.json().get("message", "Ejecutado")
                    st.toast(f"{out}", icon="💻")
                else:
                    st.toast(f"Error Intérprete HTTP {resp.status_code}", icon="⚠️")
            except Exception as e:
                st.toast(f"Fallo de Intérprete: {str(e)}", icon="❌")

        if st.button("• VERIFICAR SALUD SISTEMA"):
            st.rerun()
        
        st.markdown("<hr/>", unsafe_allow_html=True)
        st.markdown("### AUDIO E/S (VOZ)")
        st.markdown("<p style='color: #10b981; font-family: monospace;'>🟢 DEMONIO DE VOZ ACTIVO</p>", unsafe_allow_html=True)
        st.markdown("<p style='color: #6b7280; font-size: 0.75rem;'>Usa <code>Ctrl+Space</code> en segundo plano para hablar por voz.</p>", unsafe_allow_html=True)

if __name__ == "__main__":
    render_hud()
