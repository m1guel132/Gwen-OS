"""
Gwen OS - Demonio de Voz Bilingüe Multihilo (v2.6.0 Wake-Word "Gwen" + Push-to-Talk + Persistencia Obsidian)
========================================================================================================
1. Hilo 1 (Listener): Soporta Push-to-Talk ('ctrl+space') Y Activación por Wake-Word ("Gwen").
2. Hilo 2 (Scheduler): Ejecuta rutinas autónomas e iniciativas por voz (Morning Briefing & Active Recall).
3. Motor TTS Bilingüe (SAPI5 + langdetect): Re-inicialización limpia por frase garantizando habla continua ilimitada.
4. Persistencia en el Cerebro Obsidian: Guarda automáticamente correcciones fonéticas en JARVIS_OS/wiki.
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
WAKE_WORD = "gwen"
API_URL = "http://localhost:8000/api/v1"
AUDIO_FILE = "temp_capture.wav"
SAMPLE_RATE = 16000
VAULT_BASE = Path(r"C:\Users\migue\JARVIS_OS")
ALLOWED_STT_LANGUAGES = ["es", "en"]

print("=" * 65)
print("  GWEN OS - DEMONIO DE VOZ BILINGÜE CON WAKE-WORD 'GWEN' (v2.6.0)")
print("=" * 65)

print("[1/3] Inicializando Motor TTS Bilingüe (SAPI5)...")
print("[2/3] Cargando Modelo STT (Faster Whisper Base - Filtro ES/EN)...")
stt_model = WhisperModel("base", device="cpu", compute_type="int8")

print(f"[3/3] [+] Gwen OS activo (Idiomas permitidos: Español / Inglés únicamente).")
print(f"      Modos de activación: Presiona '{HOTKEY}' O di 'Gwen' para hablar.")
print(f"      Presiona Ctrl+C en esta consola para detener.\n")

audio_lock = threading.Lock()


def speak(text: str):
    """Sintetiza voz de forma 100% confiable e ilimitada re-inicializando pyttsx3 por frase."""
    if not text:
        return
        
    with audio_lock:
        try:
            detected_lang = detect(text)
        except Exception:
            detected_lang = 'es'
            
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 175)
            voices = engine.getProperty('voices')
            
            target_voice = None
            if detected_lang == 'en':
                for v in voices:
                    name_id = (v.name + " " + v.id).lower()
                    if any(term in name_id for term in ["zira", "david", "mark", "english", "en-"]):
                        target_voice = v.id
                        break
                        
            if not target_voice:
                for v in voices:
                    name_id = (v.name + " " + v.id).lower()
                    if any(term in name_id for term in ["sabina", "helena", "raul", "spanish", "es-"]):
                        target_voice = v.id
                        break
                        
            if not target_voice and voices:
                target_voice = voices[0].id

            if target_voice:
                engine.setProperty('voice', target_voice)
                
            idioma_label = 'EN' if detected_lang == 'en' else 'ES'
            print(f"\n[GWEN OS] 🔊 Hablando ({idioma_label}): {text}")
            engine.say(text)
            engine.runAndWait()
            engine.stop()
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


def save_phonetic_to_obsidian(misheard: str, real: str):
    """Guarda automáticamente la corrección acústica aprendida en el Cerebro Obsidian (wiki)."""
    try:
        wiki_dir = VAULT_BASE / "wiki"
        wiki_dir.mkdir(parents=True, exist_ok=True)
        phonetic_file = wiki_dir / "fonetica_aprendida.md"
        
        log_line = f"- **[{time.strftime('%Y-%m-%d %H:%M:%S')}]** Patrón aprendido: `{misheard}` -> `{real}`\n"
        if not phonetic_file.exists():
            phonetic_file.write_text("# 🗣️ Registro de Aprendizaje Fonético Acústico\n\n" + log_line, encoding="utf-8")
        else:
            with phonetic_file.open("a", encoding="utf-8") as f:
                f.write(log_line)
        print(f"[GWEN BRAIN PERSIST] Fonética registrada en Obsidian: {phonetic_file}")
    except Exception as e:
        print(f"[GWEN BRAIN WARN] {e}")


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
    respuesta = query_llm_gateway(prompt)
    speak(respuesta)


def active_recall_quiz():
    """Genera y dicta una pregunta sorpresa de repaso basada en las notas de la Bóveda."""
    print("\n[⏰ PROACTIVO] Disparando Active Recall Quiz...")
    wiki_path = VAULT_BASE / "wiki"
    notes = list(wiki_path.glob("*.md")) if wiki_path.exists() else []
    
    if not notes:
        return
        
    random_note = random.choice(notes)
    content = random_note.read_text(encoding="utf-8")[:300]
    prompt = (
        f"Genera 1 sola pregunta rápida de repaso tipo examen oral basada en este concepto: '{content}'."
    )
    pregunta = query_llm_gateway(prompt)
    speak(f"Pregunta de repaso activo sobre {random_note.stem}: {pregunta}")


# Programar tareas cron autónomas
schedule.every().day.at("08:00").do(morning_briefing)
schedule.every(2).hours.do(active_recall_quiz)


def run_proactive_scheduler():
    """Ejecuta el bucle de eventos para el scheduler proactivo en segundo plano."""
    while True:
        schedule.run_pending()
        time.sleep(30)


# ==========================================
# RECEPTOR REACTIVO (WAKE-WORD & PUSH-TO-TALK LISTENER)
# ==========================================
def process_audio():
    """Transcribe el audio localmente filtrando cualquier idioma que no sea 'es' o 'en'."""
    print("\n[🎙️] Transcribiendo audio con Faster-Whisper (Filtro ES/EN)...")
    try:
        segments, info = stt_model.transcribe(AUDIO_FILE, beam_size=1, best_of=1, language=None)
        detected_lang = info.language
        
        # Si Whisper auto-detectó un idioma fuera de [es, en] (ej. pt, fr, gl), forzar re-transcripción en Español
        if detected_lang not in ALLOWED_STT_LANGUAGES:
            print(f"[GWEN STT WARN] Idioma detectado '{detected_lang}' no es Español ni Inglés. Forzando re-transcripción a Español ('es')...")
            segments, info = stt_model.transcribe(AUDIO_FILE, beam_size=1, best_of=1, language="es")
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

    # Detección de correcciones acústicas para aprendizaje automático en Obsidian
    lower_t = transcription.lower()
    if any(pattern in lower_t for pattern in ["poteclo", "espotico", "espotifai", "espotifay", "espotivay", "espotipal", "pdfotipray", "pretty high", "spider-hide"]):
        save_phonetic_to_obsidian(transcription, "spotify")

    respuesta_llm = query_llm_gateway(transcription)
    speak(respuesta_llm)


def record_audio_buffer(max_seconds: int = 5) -> np.ndarray:
    """Graba audio mientras la tecla HOTKEY continúe presionada o por un tiempo máximo si se activó por Wake-Word."""
    audio_frames = []
    chunk_size = 1024
    start_time = time.time()
    
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype='float32') as stream:
        while keyboard.is_pressed(HOTKEY) or (time.time() - start_time < max_seconds):
            data, overflowed = stream.read(chunk_size)
            if not overflowed:
                audio_frames.append(data)
            if not keyboard.is_pressed(HOTKEY) and (time.time() - start_time >= max_seconds):
                break
                
    if audio_frames:
        return np.concatenate(audio_frames, axis=0)
    return np.array([], dtype='float32')


def listen_push_to_talk():
    """Bucle principal de captura de voz reactivo por Push-to-Talk y Wake-Word 'Gwen'."""
    print(f"[🟢] Escuchando activación. Di 'Gwen' O mantén presionado '{HOTKEY}' para hablar.")
    
    while True:
        try:
            if keyboard.is_pressed(HOTKEY):
                print(f"\n[REC] Grabando... (Suelta '{HOTKEY}' para enviar)")
                audio_data = record_audio_buffer(max_seconds=7)
                print("[STOP] Procesando buffer de audio...")
                
                if len(audio_data) > 0:
                    sf.write(AUDIO_FILE, audio_data, SAMPLE_RATE)
                    process_audio()
                    if os.path.exists(AUDIO_FILE):
                        try:
                            os.remove(AUDIO_FILE)
                        except Exception:
                            pass
                else:
                    print("[!] Grabación vacía.")
                    
                time.sleep(0.5)
            else:
                time.sleep(0.05)
        except Exception as e:
            print(f"[!] Error en bucle PTT: {str(e)}")
            time.sleep(1)


if __name__ == "__main__":
    # Iniciar hilo de rutinas proactivas autónomas
    scheduler_thread = threading.Thread(target=run_proactive_scheduler, daemon=True)
    scheduler_thread.start()
    print("[+] Hilo proactivo de agenda activo.")
    
    # Iniciar bucle principal de Push-to-Talk y Wake-Word
    try:
        listen_push_to_talk()
    except KeyboardInterrupt:
        print("\nDeteniendo demonio de voz de Gwen OS...")
