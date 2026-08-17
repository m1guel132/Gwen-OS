"""
Herramienta Diagnosticador de Micrófono & Audio (V.A.U.L.T. OS)
================================================================
1. Lista todos los dispositivos de audio (Entrada / Micrófonos).
2. Graba 5 segundos de prueba del micrófono predeterminado o seleccionado.
3. Mide la amplitud / volumen del audio (RMS & Peak) para confirmar recepción física.
4. Ejecuta la transcripción STT (Faster-Whisper) y reproduce voz de prueba (TTS).

Uso:
    py test_microphone.py
"""

import sounddevice as sd
import soundfile as sf
import numpy as np
import pyttsx3
import time
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
DURATION = 5  # Segundos de grabación
TEST_WAV = "test_mic_output.wav"


def list_input_devices():
    print("=" * 60)
    print("  DIAGNÓSTICO DE DISPOSITIVOS DE ENTRADA DE AUDIO (MICRÓFONOS)")
    print("=" * 60)
    devices = sd.query_devices()
    default_input = sd.default.device[0]
    
    input_devices = []
    for i, dev in enumerate(devices):
        if dev["max_input_channels"] > 0:
            is_default = " [PREDETERMINADO]" if i == default_input else ""
            print(f"  ID [{i}]: {dev['name']} ({dev['max_input_channels']} canales){is_default}")
            input_devices.append((i, dev["name"]))
    
    print("=" * 60)
    return input_devices, default_input


def record_and_test(device_id: int):
    print(f"\n[1/4] Probando grabación de {DURATION} segundos en Dispositivo ID [{device_id}]...")
    print("      👉 HABLA AHORA POR EL MICRÓFONO (di algo fuerte)...")
    
    for count in range(DURATION, 0, -1):
        print(f"      Grabando... {count}s", end="\r", flush=True)
        time.sleep(1)
    print()

    audio = sd.rec(int(DURATION * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, device=device_id, dtype='float32')
    sd.wait()

    # Análisis de volumen
    rms = np.sqrt(np.mean(audio**2))
    peak = np.max(np.abs(audio))

    print(f"\n[2/4] Análisis de Amplitud del Audio:")
    print(f"      - Volumen Promedio (RMS): {rms:.6f}")
    print(f"      - Amplitud Máxima (Peak): {peak:.6f}")

    if peak < 0.01:
        print("      ❌ ADVERTENCIA: El volumen es extremadamente bajo (< 0.01).")
        print("         Es probable que el micrófono esté silenciado o deshabilitado en Windows.")
    elif peak < 0.05:
        print("      ⚠️ AVISO: Volumen moderadamente bajo (0.01 - 0.05). Acércate al micrófono.")
        print("         AUDIO RECIBIDO FÍSICAMENTE ✅")
    else:
        print("      🟢 EXCELENTE: Audio recibido con buen volumen (Peak > 0.05) ✅")

    # Guardar archivo WAV
    sf.write(TEST_WAV, audio, SAMPLE_RATE)
    print(f"      - Archivo de prueba guardado en: {TEST_WAV}")

    # Transcripción STT
    print("\n[3/4] Probando Transcripción Local (Faster-Whisper)...")
    try:
        model = WhisperModel("base", device="cpu", compute_type="int8")
        segments, info = model.transcribe(TEST_WAV, beam_size=5, language="es")
        text = " ".join([s.text for s in segments]).strip()
        print(f"      🗣️ Transcripción Detectada: \"{text if text else '[Sin voz detectada]'}\"")
    except Exception as e:
        print(f"      ❌ Error en STT: {str(e)}")
        text = ""

    # Prueba de Altavoces (TTS)
    print("\n[4/4] Probando Síntesis de Voz (pyttsx3 / Windows SAPI5)...")
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 170)
        msg = f"Prueba de audio completada. Transcripción detectada: {text}" if text else "Prueba de audio completada. El micrófono no registró suficiente volumen."
        engine.say(msg)
        engine.runAndWait()
        print("      🔊 Síntesis de voz reproducida correctamente.")
    except Exception as e:
        print(f"      ❌ Error en TTS: {str(e)}")


if __name__ == "__main__":
    devices, default_id = list_input_devices()
    record_and_test(default_id)
