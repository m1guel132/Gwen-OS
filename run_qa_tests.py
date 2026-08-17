"""
QA Automation Test Runner & Reporter
====================================
Ejecuta la batería de pruebas de integración (Smoke, Integration, E2E)
contra el sistema bajo prueba (SUT) y genera el Test Execution Report.
"""

import sys
import json
import time
import asyncio
import httpx

API_BASE = "http://localhost:8000"

async def run_smoke_tests() -> list[dict]:
    results = []
    async with httpx.AsyncClient(timeout=10.0) as client:
        endpoints = [
            ("TC-SMK-01", "Readiness Probe General", "/health/"),
            ("TC-SMK-02", "Health Check Ollama LLM", "/health/ollama"),
            ("TC-SMK-03", "Health Check n8n Orchestrator", "/health/n8n"),
            ("TC-SMK-04", "Health Check Notion API", "/health/notion"),
        ]
        
        for tc_id, name, path in endpoints:
            start = time.perf_counter()
            try:
                resp = await client.get(f"{API_BASE}{path}")
                elapsed = (time.perf_counter() - start) * 1000
                status = "PASS" if resp.status_code == 200 else "FAIL"
                results.append({
                    "id": tc_id,
                    "name": name,
                    "given": f"API Gateway disponible en {API_BASE}",
                    "when": f"GET {path}",
                    "then": f"HTTP {resp.status_code} OK (Latencia: {elapsed:.1f}ms)",
                    "expected": "HTTP 200 OK",
                    "actual": f"HTTP {resp.status_code}",
                    "status": status,
                    "latency_ms": round(elapsed, 2)
                })
            except Exception as e:
                elapsed = (time.perf_counter() - start) * 1000
                results.append({
                    "id": tc_id,
                    "name": name,
                    "given": f"API Gateway disponible en {API_BASE}",
                    "when": f"GET {path}",
                    "then": f"Excepción de red: {str(e)}",
                    "expected": "HTTP 200 OK",
                    "actual": f"Error: {str(e)}",
                    "status": "FAIL",
                    "latency_ms": round(elapsed, 2)
                })
    return results

async def run_e2e_sync_test() -> dict:
    tc_id = "TC-E2E-01"
    name = "Pipeline ETL Notion -> Obsidian"
    start = time.perf_counter()
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            resp = await client.post(f"{API_BASE}/api/v1/sync?classify=false")
            elapsed = (time.perf_counter() - start) * 1000
            data = resp.json() if resp.status_code == 200 else {}
            status = "PASS" if resp.status_code == 200 and data.get("success") else "FAIL"
            return {
                "id": tc_id,
                "name": name,
                "given": "Notion API Adapter y Obsidian FS Adapter configurados",
                "when": "POST /api/v1/sync?classify=false",
                "then": f"HTTP {resp.status_code} - Persistidas {data.get('total_persisted', 0)} notas",
                "expected": "HTTP 200 OK con success=true",
                "actual": f"HTTP {resp.status_code} (persisted: {data.get('total_persisted', 0)})",
                "status": status,
                "latency_ms": round(elapsed, 2)
            }
        except Exception as e:
            elapsed = (time.perf_counter() - start) * 1000
            return {
                "id": tc_id,
                "name": name,
                "given": "Notion API Adapter y Obsidian FS Adapter configurados",
                "when": "POST /api/v1/sync",
                "then": f"Excepción de ejecución: {str(e)}",
                "expected": "HTTP 200 OK con success=true",
                "actual": f"Error: {str(e)}",
                "status": "FAIL",
                "latency_ms": round(elapsed, 2)
            }

async def main():
    print("=" * 60)
    print("  QA AUTOMATION & INTEGRATION TEST RUNNER")
    print("=" * 60)
    
    smoke_results = await run_smoke_tests()
    e2e_result = await run_e2e_sync_test()
    all_tests = smoke_results + [e2e_result]
    
    print("\n--- TEST EXECUTION SUMMARY ---")
    pass_count = sum(1 for t in all_tests if t["status"] == "PASS")
    fail_count = len(all_tests) - pass_count
    
    for t in all_tests:
        badge = "[PASS]" if t["status"] == "PASS" else "[FAIL]"
        print(f"{badge} [{t['id']}] {t['name']} - {t['latency_ms']}ms")
        
    print(f"\nTotal: {len(all_tests)} | Pass: {pass_count} | Fail: {fail_count}")

if __name__ == "__main__":
    asyncio.run(main())
