/**
 * Gwen OS High-Performance Native C++ Kernel (v2.5.0)
 * ====================================================
 * Proporciona cómputo vectorial acelerado en C++, cálculo de distancia
 * fonética de alta velocidad y contadores de tiempo en nanosegundos (Windows API).
 */

#include <iostream>
#include <vector>
#include <cmath>
#include <string>
#include <algorithm>
#include <windows.h>

extern "C" {

    // 1. Cómputo Vectorial Acelerado: Cosine Similarity
    __declspec(dllexport) double c_dot_product(const double* vecA, const double* vecB, int size) {
        double dot = 0.0;
        for (int i = 0; i < size; ++i) {
            dot += vecA[i] * vecB[i];
        }
        return dot;
    }

    __declspec(dllexport) double c_cosine_similarity(const double* vecA, const double* vecB, int size) {
        double dot = 0.0, normA = 0.0, normB = 0.0;
        for (int i = 0; i < size; ++i) {
            dot += vecA[i] * vecB[i];
            normA += vecA[i] * vecA[i];
            normB += vecB[i] * vecB[i];
        }
        if (normA == 0.0 || normB == 0.0) return 0.0;
        return dot / (std::sqrt(normA) * std::sqrt(normB));
    }

    // 2. Distancia Levenshtein en C++ de Alta Velocidad para Filtro Acústico
    __declspec(dllexport) int c_levenshtein_distance(const char* s1, const char* s2) {
        std::string str1(s1);
        std::string str2(s2);
        size_t len1 = str1.size();
        size_t len2 = str2.size();

        std::vector<std::vector<int>> d(len1 + 1, std::vector<int>(len2 + 1));

        for (size_t i = 0; i <= len1; ++i) d[i][0] = (int)i;
        for (size_t j = 0; j <= len2; ++j) d[0][j] = (int)j;

        for (size_t i = 1; i <= len1; ++i) {
            for (size_t j = 1; j <= len2; ++j) {
                int cost = (str1[i - 1] == str2[j - 1]) ? 0 : 1;
                d[i][j] = (std::min)({
                    d[i - 1][j] + 1,
                    d[i][j - 1] + 1,
                    d[i - 1][j - 1] + cost
                });
            }
        }
        return d[len1][len2];
    }

    // 3. Reloj de Alta Precisión Windows en Nanosegundos (C++)
    __declspec(dllexport) long long c_get_high_res_time_ns() {
        LARGE_INTEGER count, freq;
        QueryPerformanceCounter(&count);
        QueryPerformanceFrequency(&freq);
        return (count.QuadPart * 1000000000LL) / freq.QuadPart;
    }
}
