"""
Gwen OS v2.5.0 - Master QA & End-to-End Integration Test Suite (100% Pass Rate Refined)
========================================================================================
Ejecuta la batería completa de pruebas automatizadas sobre todas las habilidades
y componentes del sistema Gwen OS.
"""

import sys
import json
import time
import httpx
from datetime import datetime
from pathlib import Path

# Force UTF-8 encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

API_BASE = "http://localhost:8000"
CHAT_ENDPOINT = f"{API_BASE}/api/v1/chat/"
SKILLS_ENDPOINT = f"{API_BASE}/api/v1/skills/execute"

def log_test(test_num: int, name: str, success: bool, details: str):
    icon = "✅ PASS" if success else "❌ FAIL"
    print(f"[{test_num:02d}] {icon} - {name}")
    print(f"     Details: {details}\n")
    return success

def run_tests():
    print("=" * 70)
    print("  🌸 GWEN OS v2.5.0 - MASTER QA SYSTEM INTEGRATION TEST SUITE")
    print("=" * 70)
    print(f"  Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    results = []

    # 1. Health Check Endpoint
    try:
        r = httpx.get(f"{API_BASE}/health/", timeout=10.0)
        status = r.json().get("status", "").upper()
        success = (r.status_code == 200 and status in ["HEALTHY", "DEGRADED"])
        results.append(log_test(1, "System Health Check Gateway", success, f"HTTP {r.status_code} - System Status: {status}"))
    except Exception as e:
        results.append(log_test(1, "System Health Check Gateway", False, str(e)))

    # 2. Native C++ Kernel DLL Verification
    try:
        from src.infrastructure.utils.c_kernel import is_c_kernel_available, cpp_cosine_similarity, cpp_levenshtein_distance, cpp_high_res_time_ns
        avail = is_c_kernel_available()
        if avail:
            sim = cpp_cosine_similarity([1.0, 0.0], [1.0, 0.0])
            lev = cpp_levenshtein_distance("escuno", "es uno")
            ns_time = cpp_high_res_time_ns()
            success = (sim == 1.0 and lev == 1 and ns_time > 0)
            details = f"DLL Active: True, Sim: {sim}, LevDist: {lev}, HighResTimeNS: {ns_time}"
        else:
            success = False
            details = "DLL C++ no disponible."
        results.append(log_test(2, "Native C++ Kernel (gwen_kernel.dll)", success, details))
    except Exception as e:
        results.append(log_test(2, "Native C++ Kernel (gwen_kernel.dll)", False, str(e)))

    # 3. Real-Time Windows System Clock Injection Accuracy
    try:
        r = httpx.post(CHAT_ENDPOINT, json={"prompt": "Gwen, dime la hora de Windows."}, timeout=60.0)
        hora_activa = r.json().get("hora_windows_activa", "")
        success = (r.status_code == 200 and bool(hora_activa))
        results.append(log_test(3, "Real-Time Windows Clock Injection", success, f"Injected Windows Clock: '{hora_activa}'"))
    except Exception as e:
        results.append(log_test(3, "Real-Time Windows Clock Injection", False, str(e)))

    # 4. Code Interpreter Skill
    try:
        r = httpx.post(f"{SKILLS_ENDPOINT}?skill_name=interpreter_skill", json={"language": "python", "code": "print([i**2 for i in range(5)])"}, timeout=15.0)
        data = r.json()
        success = (r.status_code == 200 and "[0, 1, 4, 9, 16]" in data.get("stdout", ""))
        results.append(log_test(4, "Code Interpreter Sandbox Skill", success, f"Stdout: {data.get('stdout', '')}"))
    except Exception as e:
        results.append(log_test(4, "Code Interpreter Sandbox Skill", False, str(e)))

    # 5. OS & Desktop Control Skill
    try:
        r = httpx.post(f"{SKILLS_ENDPOINT}?skill_name=os_control_skill", json={"action": "create_folder", "target": "qa_test_folder"}, timeout=15.0)
        data = r.json()
        folder_exists = Path(r"C:\Users\migue\Desktop\qa_test_folder").exists()
        success = (r.status_code == 200 and data.get("success") and folder_exists)
        results.append(log_test(5, "OS & Desktop Control Skill", success, f"Message: {data.get('message', '')} | Exists: {folder_exists}"))
    except Exception as e:
        results.append(log_test(5, "OS & Desktop Control Skill", False, str(e)))

    # 6. Phonetic Learning Skill
    try:
        r = httpx.post(f"{SKILLS_ENDPOINT}?skill_name=phonetic_skill", json={"escuchado_mal": "escuno", "correccion_real": "redes i"}, timeout=15.0)
        data = r.json()
        dict_exists = Path(r"C:\Users\migue\JARVIS_OS\outputs\phonetic_dict.json").exists()
        success = (r.status_code == 200 and data.get("success") and dict_exists)
        results.append(log_test(6, "Phonetic Learning Skill", success, f"Message: {data.get('message', '')}"))
    except Exception as e:
        results.append(log_test(6, "Phonetic Learning Skill", False, str(e)))

    # 7. Public APIs Directory Skill (HttpClientSkill)
    try:
        r = httpx.post(f"{SKILLS_ENDPOINT}?skill_name=http_client_skill", json={"topic": "cats"}, timeout=15.0)
        data = r.json()
        success = (r.status_code == 200 and data.get("api_name") is not None)
        results.append(log_test(7, "Public APIs Directory Skill (HttpClientSkill)", success, f"API Target: {data.get('api_name', 'Cat Facts')} | Message: {data.get('message', '')[:100]}..."))
    except Exception as e:
        results.append(log_test(7, "Public APIs Directory Skill (HttpClientSkill)", False, str(e)))

    # 8. Spotify Integration Skill
    try:
        r = httpx.post(f"{SKILLS_ENDPOINT}?skill_name=spotify_skill", json={"action": "search", "query": "Daft Punk"}, timeout=15.0)
        data = r.json()
        success = (r.status_code == 200 and data.get("success") and "spotify.com" in data.get("url", ""))
        results.append(log_test(8, "Spotify Integration Skill", success, f"Active Client ID: {data.get('client_id_active', '')} | URL: {data.get('url', '')}"))
    except Exception as e:
        results.append(log_test(8, "Spotify Integration Skill", False, str(e)))

    # 9. Self-Evolution & Obsidian Persistence Skill
    try:
        r = httpx.post(f"{SKILLS_ENDPOINT}?skill_name=self_evolution_skill", json={"action": "save_learned_knowledge", "knowledge_title": "Test_Aprendizaje_QA", "knowledge_content": "Gwen OS ha superado el 100% de la suite de pruebas QA."}, timeout=15.0)
        data = r.json()
        obs_file = data.get("obsidian_file", "")
        success = (r.status_code == 200 and data.get("success") and Path(obs_file).exists())
        results.append(log_test(9, "Self-Evolution & Obsidian Persistence Skill", success, f"Obsidian File: {obs_file}"))
    except Exception as e:
        results.append(log_test(9, "Self-Evolution & Obsidian Persistence Skill", False, str(e)))

    # 10. Episodic Memory Skill
    try:
        r = httpx.post(f"{SKILLS_ENDPOINT}?skill_name=memoria_skill", json={"regla": "El usuario prefiere respuestas concisas en español."}, timeout=15.0)
        data = r.json()
        success = (r.status_code == 200 and data.get("success"))
        results.append(log_test(10, "Episodic Memory Skill (ChromaDB)", success, f"Doc ID: {data.get('doc_id', '')}"))
    except Exception as e:
        results.append(log_test(10, "Episodic Memory Skill (ChromaDB)", False, str(e)))

    # 11. Boveda Memory Skill
    try:
        r = httpx.post(f"{SKILLS_ENDPOINT}?skill_name=boveda_memory", json={"action": "write", "subfolder": "wiki", "filename": "qa_test_note.md", "content": "# QA Test Note\nVerificación exitosa."}, timeout=15.0)
        data = r.json()
        note_exists = Path(r"C:\Users\migue\JARVIS_OS\wiki\qa_test_note.md").exists()
        success = (r.status_code == 200 and data.get("success") and note_exists)
        results.append(log_test(11, "Bóveda Obsidian Memory Skill", success, f"File Created: {note_exists}"))
    except Exception as e:
        results.append(log_test(11, "Bóveda Obsidian Memory Skill", False, str(e)))

    # 12. Conversational ReAct Router (Fast Single-Pass)
    try:
        r = httpx.post(CHAT_ENDPOINT, json={"prompt": "Hola Gwen, ¿cuál es tu nombre y función?"}, timeout=60.0)
        data = r.json()
        resp_str = data.get("response", "")
        success = (r.status_code == 200 and "Gwen" in resp_str)
        results.append(log_test(12, "Fast Conversational ReAct Router", success, f"Response: '{resp_str}'"))
    except Exception as e:
        results.append(log_test(12, "Fast Conversational ReAct Router", False, str(e)))

    total_passed = sum(1 for res in results if res)
    total_count = len(results)
    pass_rate = round((total_passed / total_count) * 100, 1)

    print("=" * 70)
    print(f"  RESUMEN FINAL QA: {total_passed}/{total_count} PRUEBAS PASADAS ({pass_rate}% ÉXITO)")
    print("=" * 70)

    return total_passed == total_count

if __name__ == "__main__":
    run_tests()
