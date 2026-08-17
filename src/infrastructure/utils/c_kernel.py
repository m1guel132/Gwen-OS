"""
Python Adapter for Native C++ Kernel Extension (gwen_kernel.dll)
==================================================================
Carga la librería DLL compilada en C++ con optimizaciones -O3 para cómputo
vectorial acelerado, cálculo de distancia de edición acústica y reloj de alta resolución.
"""

import os
import sys
import ctypes
from pathlib import Path

DLL_PATH = Path(__file__).resolve().parent.parent.parent / "native" / "gwen_kernel.dll"

_cpp_kernel = None

if DLL_PATH.exists():
    try:
        if hasattr(os, "add_dll_directory"):
            os.add_dll_directory(str(DLL_PATH.parent))
        _cpp_kernel = ctypes.CDLL(str(DLL_PATH), winmode=0)
        
        # Define argtypes and restype
        _cpp_kernel.c_dot_product.argtypes = [ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_double), ctypes.c_int]
        _cpp_kernel.c_dot_product.restype = ctypes.c_double
        
        _cpp_kernel.c_cosine_similarity.argtypes = [ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_double), ctypes.c_int]
        _cpp_kernel.c_cosine_similarity.restype = ctypes.c_double
        
        _cpp_kernel.c_levenshtein_distance.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
        _cpp_kernel.c_levenshtein_distance.restype = ctypes.c_int
        
        _cpp_kernel.c_get_high_res_time_ns.argtypes = []
        _cpp_kernel.c_get_high_res_time_ns.restype = ctypes.c_longlong

        print(f"[C++ KERNEL] Núcleo nativo C++ cargado exitosamente desde: {DLL_PATH}")
    except Exception as e:
        print(f"[C++ KERNEL WARN] Fallo al cargar DLL C++: {e}")


def is_c_kernel_available() -> bool:
    return _cpp_kernel is not None


def cpp_cosine_similarity(vec_a: list, vec_b: list) -> float:
    """Calcula la similitud de coseno acelerada en C++."""
    if not _cpp_kernel or len(vec_a) != len(vec_b) or not vec_a:
        return 0.0
    arr_a = (ctypes.c_double * len(vec_a))(*vec_a)
    arr_b = (ctypes.c_double * len(vec_b))(*vec_b)
    return float(_cpp_kernel.c_cosine_similarity(arr_a, arr_b, len(vec_a)))


def cpp_levenshtein_distance(str1: str, str2: str) -> int:
    """Calcula la distancia fonética/textual en C++."""
    if not _cpp_kernel:
        return abs(len(str1) - len(str2))
    return int(_cpp_kernel.c_levenshtein_distance(str1.encode('utf-8'), str2.encode('utf-8')))


def cpp_high_res_time_ns() -> int:
    """Obtiene el contador de tiempo en nanosegundos vía C++ (Windows API)."""
    if not _cpp_kernel:
        import time
        return int(time.time() * 1e9)
    return int(_cpp_kernel.c_get_high_res_time_ns())


if __name__ == "__main__":
    print("Disponible C++ Kernel:", is_c_kernel_available())
    if is_c_kernel_available():
        print("C++ Similitud Coseno [1,0] y [1,0]:", cpp_cosine_similarity([1.0, 0.0], [1.0, 0.0]))
        print("C++ Levenshtein 'escuno' -> 'es uno':", cpp_levenshtein_distance("escuno", "es uno"))
        print("C++ Reloj NS:", cpp_high_res_time_ns())
