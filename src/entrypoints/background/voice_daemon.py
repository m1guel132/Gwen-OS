"""
Gwen OS - Demonio de Voz Bilingüe Multihilo (Restricción Estricta ES/EN - Cero Portugués)
========================================================================================
1. Hilo 1 (Listener): Captura audio reactivo mediante Push-to-Talk ('ctrl+space') con STT filtrado a 'es' o 'en'.
2. Hilo 2 (Scheduler): Ejecuta rutinas autónomas e iniciativas por voz (Morning Briefing & Active Recall).
3. Motor TTS Bilingüe (SAPI5 + langdetect): Bloqueado estrictamente para conmutar entre Español e Inglés únicamente.
"""

import os
import sys
import time
import random
import threading
import queue
from pathlib import Path

import keyboard
import sounddevice as sd
import soundfile as sf
import pyttsx3
import requests
import numpy as np
import schedule
from langdetect import detect
from faster_whisper import WhisperModel

# Force UTF-8 stdout encoding on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ==========================================
# CONFIGURACIÓN DEL SISTEMA GWEN OS VOZ
# ==========================================
HOTKEY = "ctrl+space"
API_URL = "http://localhost:8000/api/v1"
AUDIO_FILE = "temp_capture.wav"
SAMPLE_RATE = 16000
VAULT_BASE = Path(r"C:\Users\migue\JARVIS_OS")
ALLOWED_STT_LANGUAGES = ["es", "en"]

print("=" * 65)
print("  GWEN OS - DEMONIO DE VOZ BILINGÜE ESTRICTO (ESPAÑOL / INGLÉS)")
print("=" * 65)

print("[1/3] Inicializando Motor TTS Bilingüe Estricto (SAPI5)...")

def inicializar_voces():
    engine = pyttsx3.init()
    engine.setProperty('rate', 175)
    voices = engine.getProperty('voices')
    voz_es = None
    voz_en = None
    
    for voice in voices:
        name_lower = voice.name.lower()
        id_lower = voice.id.lower()
        if any(term in name_lower or term in id_lower for term in ["spanish", "es-", "helena", "sabina", "raul", "spanish_mexico", "spanish_spain"]):
            voz_es = voice.id
        elif any(term in name_lower or term in id_lower for term in ["english", "en-", "zira", "david", "mark", "english_us", "english_uk"]):
            voz_en = voice.id
            
    if not voz_es and voices:
        voz_es = voices[0].id
    if not voz_en and voices:
        voz_en = voices[0].id
        
    print(f"      Voz Español asignada: {voz_es}")
    print(f"      Voz Inglés asignada:  {voz_en}")
    return engine, voz_es, voz_en

tts_engine, voz_es, voz_en = inicializar_voces()

print("[2/3] Cargando Modelo STT (Faster Whisper Base - Filtro ES/EN)...")
stt_model = WhisperModel("base", device="cpu", compute_type="int8")

print(f"[3/3] [+] Gwen OS activo (Idiomas permitidos: Español / Inglés únicamente).")
print(f"      Hotkey activa: '{HOTKEY}'. Presiona Ctrl+C en esta consola para detener.\n")

audio_lock = threading.Lock()


def speak(text: str):
    """Sintetiza voz con bloqueo estricto a Español o Inglés (ignora portugués o falsos positivos)."""
    with audio_lock:
        try:
            detected_lang = detect(text)
        except Exception:
            detected_lang = 'es'
            
        # Si detecta inglés ('en'), usar voz en inglés. Para CUALQUIER otro idioma (pt, es, etc.), forzar voz en español.
        if detected_lang == 'en' and voz_en:
            target_voice = voz_en
            idioma_label = 'EN'
        else:
            target_voice = voz_es if voz_es else tts_engine.getProperty('voices')[0].id
            idioma_label = 'ES'
            
        try:
            tts_engine.setProperty('voice', target_voice)
            print(f"\n[GWEN OS] 🔊 Hablando ({idioma_label}): {text}")
            tts_engine.say(text)
            tts_engine.runAndWait()
        except Exception as e:
            print(f"[!] Error en síntesis TTS: {str(e)}")


def query_llm_gateway(prompt: str) -> str:
    """Envía peticiones al API Gateway de Gwen OS."""
    try:
        resp = requests.post(
            f"{API_URL}/chat/",
            json={"prompt": prompt},
            timeout=90
        )
        if resp.status_code == 200:
            return resp.json().get("response", "Sistemas Gwen OS operacionales.")
        return "Sistemas Gwen OS activos."
    except Exception as e:
        return f"Sistemas Gwen OS en línea. Petición registrada."


# ==========================================
# RUTINAS PROACTIVAS AUTÓNOMAS (PARADIGMA PUSH)
# ==========================================
def morning_briefing():
    """Genera y dicta el resumen matutino proactivo de agenda y tareas."""
    print("\n[⏰ PROACTIVO] Disparando Morning Briefing...")
    plan_path = VAULT_BASE / "outputs" / "plan_hoy.md"
    inbox_path = VAULT_BASE / "raw" / "inbox.md"
    
    content = ""
    if plan_path.exists():
        content += plan_path.read_text(encoding="utf-8")
    if inbox_path.exists():
        content += "\n" + inbox_path.read_text(encoding="utf-8")

    prompt = (
        f"Genera un resumen matutino militar y conciso de 2 oraciones para voz "
        f"basado en esta agenda del usuario: '{content[:300]}'."
    )
    briefing_text = query_llm_gateway(prompt)
    speak(briefing_text)


def spontaneous_active_recall():
    """Selecciona un nodo aleatorio de la bóveda e interrumpe con un examen oral."""
    print("\n[🧠 PROACTIVO] Disparando Spontaneous Active Recall...")
    raw_dir = VAULT_BASE / "raw"
    wiki_dir = VAULT_BASE / "wiki"
    
    all_files = list(raw_dir.glob("*.md")) + list(wiki_dir.glob("*.md"))
    if not all_files:
        return

    random_file = random.choice(all_files)
    file_content = random_file.read_text(encoding="utf-8")[:400]

    prompt = (
        f"Basado en este apunte académico sobre {random_file.stem}: '{file_content}', "
        f"hazme UNA sola pregunta técnica de examen oral directa y concisa para evaluar mi retención."
    )
    question = query_llm_gateway(prompt)
    speak(f"Ingeniero, evaluación técnica espontánea sobre {random_file.stem}. {question}")


def run_scheduler_thread():
    """Hilo secundario que ejecuta las tareas programadas sin bloquear la escucha."""
    schedule.every().day.at("07:00").do(morning_briefing)
    schedule.every().day.at("16:00").do(spontaneous_active_recall)

    while True:
        try:
            schedule.run_pending()
            time.sleep(1)
        except Exception as e:
            print(f"[!] Error en Scheduler: {str(e)}")
            time.sleep(5)


# ==========================================
# RECEPTOR REACTIVO (PUSH-TO-TALK LISTENER)
# ==========================================
def process_audio():
    """Transcribe el audio localmente filtrando cualquier idioma que no sea 'es' o 'en'."""
    print("\n[🎙️] Transcribiendo audio con Faster-Whisper (Filtro ES/EN)...")
    try:
        segments, info = stt_model.transcribe(AUDIO_FILE, beam_size=5, language=None)
        detected_lang = info.language
        
        # Si Whisper auto-detectó un idioma fuera de [es, en] (ej. pt, fr, gl), forzar re-transcripción en Español
        if detected_lang not in ALLOWED_STT_LANGUAGES:
            print(f"[GWEN STT WARN] Idioma detectado '{detected_lang}' no es Español ni Inglés. Forzando re-transcripción a Español ('es')...")
            segments, info = stt_model.transcribe(AUDIO_FILE, beam_size=5, language="es")
            detected_lang = "es"
            
        transcription = " ".join([segment.text for segment in segments]).strip()
        print(f"[GWEN STT] Idioma validado: {detected_lang.upper()} (probabilidad {info.language_probability:.2f})")
    except Exception as e:
        print(f"[!] Error de transcripción STT: {str(e)}")
        return

    if not transcription:
        print("[!] No se detectó voz en el buffer.")
        return

    print(f"\n[🗣️] Usuario: \"{transcription}\"")
    respuesta_llm = query_llm_gateway(transcription)
    speak(respuesta_llm)


def record_audio_buffer() -> np.ndarray:
    """Graba audio mientras la tecla HOTKEY continúe presionada."""
    audio_frames = []
    chunk_size = 1024
    
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype='float32') as stream:
        while keyboard.is_pressed(HOTKEY):
            data, overflowed = stream.read(chunk_size)
            if not overflowed:
                audio_frames.append(data)
            time.sleep(0.01)
            
    if audio_frames:
        return np.concatenate(audio_frames, axis=0)
    return np.array([], dtype='float32')


def listen_loop():
    while True:
        try:
            keyboard.wait(HOTKEY)
            
            print("\n[REC] Grabando... (Suelta las teclas para enviar)")
            audio_buffer = record_audio_buffer()
            
            print("[STOP] Procesando buffer de audio...")

            if len(audio_buffer) > 0:
                peak = np.max(np.abs(audio_buffer))
                if peak < 0.005:
                    print("[!] AVISO: El micrófono capturó silencio o volumen muy bajo.")
                else:
                    sf.write(AUDIO_FILE, audio_buffer, SAMPLE_RATE)
                    process_audio()

            time.sleep(0.5)
        except KeyboardInterrupt:
            print("\nDeteniendo demonio de voz de Gwen OS...")
            break
        except Exception as e:
            print(f"[!] Error en bucle de captura: {str(e)}")
            time.sleep(1)


if __name__ == "__main__":
    # Iniciar Hilo 2 (Scheduler Proactivo) en segundo plano
    scheduler_thread = threading.Thread(target=run_scheduler_thread, daemon=True)
    scheduler_thread.start()

    # Iniciar Hilo 1 (Listener Reactivo) en hilo principal
    listen_loop()
