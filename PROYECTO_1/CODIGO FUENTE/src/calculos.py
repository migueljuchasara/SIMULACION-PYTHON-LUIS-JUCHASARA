# -*- coding: utf-8 -*-
"""
calculos.py
-----------
Contiene toda la lógica matemática de la Calculadora de Simulación:

1. Generación de números pseudoaleatorios (congruencial lineal / mixto,
   congruencial multiplicativo, congruencial aditivo).
2. Método de Cuadrados Medios (von Neumann).
3. Prueba de Promedio (prueba de medias).
4. Prueba de Varianza.
5. Prueba Chi-cuadrada (bondad de ajuste a la uniforme).
6. Prueba de Uniformidad (Kolmogorov-Smirnov).

Cada función NO dibuja nada ni imprime nada: solo calcula y devuelve
diccionarios/listas con los resultados, para que la interfaz gráfica
(ui.py) los muestre como tablas, texto o gráficos.
"""

import math
import random
import numpy as np
from scipy import stats
from scipy.integrate import odeint


# ============================================================
# 1) GENERACIÓN DE NÚMEROS PSEUDOALEATORIOS (MÉTODOS CONGRUENCIALES)
# ============================================================

def congruencial_mixto(x0, a, c, m, n):
    """
    Algoritmo Congruencial Lineal / Mixto:
        X(i+1) = (a * Xi + c) mod m
        ri = Xi / m
    """
    if m <= 0:
        raise ValueError("m debe ser mayor que 0.")
    filas = []
    xi = x0
    for i in range(1, n + 1):
        x_sig = (a * xi + c) % m
        ri = x_sig / m
        filas.append({"i": i, "x_anterior": xi, "x_actual": x_sig, "ri": ri})
        xi = x_sig
    return filas


def congruencial_multiplicativo(x0, a, m, n):
    """
    Algoritmo Congruencial Multiplicativo (caso particular del mixto con c = 0):
        X(i+1) = (a * Xi) mod m
        ri = Xi / m
    """
    return congruencial_mixto(x0, a, 0, m, n)


def congruencial_aditivo(semillas, m, n):
    """
    Algoritmo Congruencial Aditivo (Fibonacci retardado simplificado):
        X(i) = (X(i-1) + X(i-2)) mod m
    Se necesitan al menos 2 semillas iniciales.
    """
    if len(semillas) < 2:
        raise ValueError("Se requieren al menos 2 semillas para el método aditivo.")
    xs = list(semillas)
    filas = []
    for i in range(2, n + 2):
        x_nuevo = (xs[-1] + xs[-2]) % m
        ri = x_nuevo / m
        filas.append({"i": i - 1, "x_actual": x_nuevo, "ri": ri})
        xs.append(x_nuevo)
    return filas


# ============================================================
# 2) MÉTODO DE CUADRADOS MEDIOS (VON NEUMANN)
# ============================================================

def cuadrados_medios(semilla, cantidad, digitos=4):
    """
    Método de Cuadrados Medios:
        1. Se toma una semilla X0 de 'digitos' cifras.
        2. Se eleva al cuadrado (rellenando con ceros a la izquierda
           hasta tener 2*digitos cifras).
        3. Se extraen las 'digitos' cifras centrales -> X1.
        4. ri = Xi / 10^digitos
        5. Se repite el proceso con X1 como nueva semilla.

    Devuelve una lista de diccionarios con cada paso, y detecta
    degeneración (cuando el generador cae en 0 y se estanca).
    """
    max_val = 10 ** digitos
    if not (0 < semilla < max_val):
        raise ValueError(f"La semilla debe tener exactamente {digitos} cifras "
                          f"(entre 1 y {max_val - 1}).")

    filas = []
    xi = semilla
    for i in range(1, cantidad + 1):
        cuadrado = xi ** 2
        cuadrado_str = str(cuadrado).zfill(2 * digitos)

        # Extraer las cifras centrales
        inicio = (len(cuadrado_str) - digitos) // 2
        centrales_str = cuadrado_str[inicio:inicio + digitos]
        x_siguiente = int(centrales_str)
        ri = x_siguiente / max_val

        filas.append({
            "i": i,
            "x_anterior": xi,
            "cuadrado": cuadrado_str,
            "centrales": centrales_str,
            "x_actual": x_siguiente,
            "ri": ri,
        })

        if x_siguiente == 0:
            xi = x_siguiente
            break
        xi = x_siguiente

    degenerado = filas[-1]["x_actual"] == 0 if filas else False
    return filas, degenerado


# ============================================================
# 3) PRUEBA DE PROMEDIO (PRUEBA DE MEDIAS)
# ============================================================

def prueba_promedio(datos, alpha=0.05):
    """
    Prueba de Promedio para números pseudoaleatorios uniformes en (0,1).

    H0: la media de los ri es 0.5
    H1: la media de los ri es distinta de 0.5   (prueba de dos colas)

    Estadístico:
        Z0 = (r̄ - 0.5) / sqrt(1 / (12 n))      ==  (r̄ - 0.5) * sqrt(12 n)

    Regla de decisión:
        -Z(1 - alpha/2) <= Z0 <= Z(1 - alpha/2)  ->  no se rechaza H0
    """
    n = len(datos)
    if n < 2:
        raise ValueError("Se necesitan al menos 2 datos.")

    r_barra = sum(datos) / n
    z0 = (r_barra - 0.5) * math.sqrt(12 * n)
    z_critico = stats.norm.ppf(1 - alpha / 2)

    li = 0.5 - z_critico * math.sqrt(1 / (12 * n))
    ls = 0.5 + z_critico * math.sqrt(1 / (12 * n))

    acepta = -z_critico <= z0 <= z_critico

    return {
        "n": n,
        "r_barra": r_barra,
        "z0": z0,
        "z_critico": z_critico,
        "li": li,
        "ls": ls,
        "alpha": alpha,
        "acepta_h0": acepta,
    }


# ============================================================
# 4) PRUEBA DE VARIANZA
# ============================================================

def prueba_varianza(datos, alpha=0.05):
    """
    Prueba de Varianza para números pseudoaleatorios uniformes en (0,1).

    H0: sigma^2_r = 1/12
    H1: sigma^2_r != 1/12          (prueba de dos colas)

    Estadístico:
        V(r) = sum((ri - r̄)^2) / (n - 1)

    Límites de aceptación (usando distribución Chi-cuadrada con gl = n-1):
        LS = chi2(alpha/2, n-1)   / (12 (n-1))
        LI = chi2(1-alpha/2, n-1) / (12 (n-1))

    Se acepta H0 si  LI <= V(r) <= LS.
    """
    n = len(datos)
    if n < 2:
        raise ValueError("Se necesitan al menos 2 datos.")

    r_barra = sum(datos) / n
    v_r = sum((r - r_barra) ** 2 for r in datos) / (n - 1)

    gl = n - 1
    chi2_sup = stats.chi2.ppf(alpha / 2, gl)          # cola izquierda -> da el valor GRANDE de chi2 en tablas "por la derecha"
    chi2_inf = stats.chi2.ppf(1 - alpha / 2, gl)

    # NOTA: en las tablas clásicas de chi-cuadrado (como en la guía de la
    # materia), la columna "alpha/2" da el valor crítico mayor (para LS) y
    # la columna "1 - alpha/2" da el valor menor (para LI). Con scipy.stats
    # (que usa área acumulada a la izquierda) esto se invierte, por eso:
    chi2_para_ls = stats.chi2.ppf(1 - alpha / 2, gl)
    chi2_para_li = stats.chi2.ppf(alpha / 2, gl)

    denominador = 12 * gl
    ls = chi2_para_ls / denominador
    li = chi2_para_li / denominador

    acepta = li <= v_r <= ls

    return {
        "n": n,
        "gl": gl,
        "r_barra": r_barra,
        "v_r": v_r,
        "chi2_ls": chi2_para_ls,
        "chi2_li": chi2_para_li,
        "li": li,
        "ls": ls,
        "alpha": alpha,
        "acepta_h0": acepta,
    }


# ============================================================
# 5) PRUEBA CHI-CUADRADA (BONDAD DE AJUSTE A LA UNIFORME)
# ============================================================

def prueba_chi_cuadrada(datos, m=None, alpha=0.05):
    """
    Prueba Chi-cuadrada de uniformidad para números pseudoaleatorios en (0,1).

    H0: ri ~ Uniforme(0,1)
    H1: ri no ~ Uniforme(0,1)

    Pasos:
        1. Dividir (0,1) en m intervalos (por defecto m = round(sqrt(n))).
        2. Contar Oi = frecuencia observada en cada intervalo.
        3. Calcular Ei = n / m (frecuencia esperada).
        4. Chi2_0 = sum( (Oi - Ei)^2 / Ei )
        5. Comparar con chi2 crítico (gl = m - 1), prueba de una cola:
           si Chi2_0 < chi2_critico  -> no se rechaza H0.
    """
    n = len(datos)
    if n < 2:
        raise ValueError("Se necesitan al menos 2 datos.")

    if m is None:
        m = max(2, round(math.sqrt(n)))

    limites = [i / m for i in range(m + 1)]
    oi = [0] * m
    for r in datos:
        if r >= 1.0:
            idx = m - 1
        else:
            idx = int(r * m)
            idx = min(idx, m - 1)
        oi[idx] += 1

    ei = n / m
    filas = []
    chi2_0 = 0.0
    for i in range(m):
        aporte = ((oi[i] - ei) ** 2) / ei
        chi2_0 += aporte
        filas.append({
            "intervalo": f"[{limites[i]:.2f}, {limites[i+1]:.2f}{']' if i == m-1 else ')'}",
            "oi": oi[i],
            "ei": ei,
            "aporte": aporte,
        })

    gl = m - 1
    chi2_critico = stats.chi2.ppf(1 - alpha, gl)
    acepta = chi2_0 < chi2_critico

    return {
        "n": n,
        "m": m,
        "gl": gl,
        "filas": filas,
        "chi2_0": chi2_0,
        "chi2_critico": chi2_critico,
        "alpha": alpha,
        "acepta_h0": acepta,
    }


# ============================================================
# 6) PRUEBA DE UNIFORMIDAD (KOLMOGOROV-SMIRNOV)
# ============================================================

# Valores críticos clásicos D(alpha) = c_alpha / sqrt(n)  (aproximación grande n)
_KS_C_ALPHA = {
    0.20: 1.07,
    0.15: 1.14,
    0.10: 1.22,
    0.05: 1.36,
    0.01: 1.63,
}


def prueba_uniformidad_ks(datos, alpha=0.05):
    """
    Prueba de Kolmogorov-Smirnov para uniformidad en (0,1).

    H0: ri ~ Uniforme(0,1)
    H1: ri no ~ Uniforme(0,1)

    Pasos:
        1. Ordenar los ri de menor a mayor.
        2. Calcular Fo(ri) = i/n  (frecuencia acumulada observada).
        3. Comparar contra F(ri) = ri (frecuencia acumulada esperada, uniforme).
        4. D = max( | Fo(ri) - ri | )
        5. Comparar D contra D_critico = c(alpha) / sqrt(n).
           Si D < D_critico -> no se rechaza H0.
    """
    n = len(datos)
    if n < 2:
        raise ValueError("Se necesitan al menos 2 datos.")

    ordenados = sorted(datos)
    filas = []
    d_max = 0.0
    for i, r in enumerate(ordenados, start=1):
        fo = i / n
        diff = abs(fo - r)
        d_max = max(d_max, diff)
        filas.append({"i": i, "ri": r, "fo": fo, "diferencia": diff})

    c_alpha = _KS_C_ALPHA.get(round(alpha, 2), 1.36)
    d_critico = c_alpha / math.sqrt(n)
    acepta = d_max < d_critico

    return {
        "n": n,
        "filas": filas,
        "d_max": d_max,
        "d_critico": d_critico,
        "alpha": alpha,
        "acepta_h0": acepta,
    }


# ============================================================
# 7) GENERACIÓN DE VARIABLE ALEATORIA POR TRAMOS (transformada inversa)
# ============================================================

def generar_variable_tramos(n, rng=None):
    """
    Reproduce el ejercicio de la Hoja 1 del Excel: se generan n números
    pseudoaleatorios ri = RAND() y se transforman con una función definida
    por tramos (transformada inversa de una distribución empírica con tres
    tramos, cada uno con probabilidad 1/3):

        ri < 1/3          ->  C = 8  + 6*ri     tramo [8, 10)
        1/3 <= ri < 2/3   ->  C = 6  + 12*ri    tramo [10, 14)
        ri >= 2/3         ->  C = 12 + 3*ri     tramo [14, 15]

    Fórmula original de la hoja de cálculo:
        =IF(ri<(1/3), 8+6*ri, IF(ri<(2/3), 6+12*ri, 12+3*ri))
    """
    if n < 1:
        raise ValueError("La cantidad de números debe ser al menos 1.")
    rng = rng or random

    filas = []
    for i in range(1, n + 1):
        r = rng.random()
        if r < 1 / 3:
            c = 8 + 6 * r
            tramo = "[8, 10)"
        elif r < 2 / 3:
            c = 6 + 12 * r
            tramo = "[10, 14)"
        else:
            c = 12 + 3 * r
            tramo = "[14, 15]"
        filas.append({"i": i, "r": r, "valor": c, "tramo": tramo})

    valores = [f["valor"] for f in filas]
    resumen = {
        "n": n,
        "media": sum(valores) / n,
        "minimo": min(valores),
        "maximo": max(valores),
    }
    return filas, resumen


# ============================================================
# 8) GENERACIÓN DE VARIABLES K-ERLANG Y EXPONENCIAL (Hoja 1, columnas H y J)
# ============================================================
#
# Reproduce las fórmulas de la hoja de cálculo:
#
#   K-ERLANG:     H = GAMMAINV(RAND(), K, MEDIA/K)
#   EXPONENCIAL:  J = GAMMAINV(RAND(), 1, MEDIA)
#
# Donde MEDIA (F28) es la media deseada de la exponencial base y
# K (F29) es el número de fases (parámetro de forma) de la Erlang.
#
# GAMMAINV(p, alpha, beta) es la inversa de la CDF Gamma con forma
# 'alpha' y escala 'beta'. Con scipy esto es stats.gamma.ppf(p, alpha,
# scale=beta). Para alpha = 1 la Gamma coincide con la Exponencial de
# media 'beta', por lo que también puede calcularse de forma cerrada
# como  X = -beta * ln(1 - p).

def generar_exponencial(n, media, rng=None):
    """
    Genera 'n' valores de una variable Exponencial de media 'media'
    mediante el método de la transformada inversa:

        ri = RAND()
        X  = -media * ln(1 - ri)      (equivalente a GAMMAINV(ri, 1, media))
    """
    if n < 1:
        raise ValueError("La cantidad de números debe ser al menos 1.")
    if media <= 0:
        raise ValueError("La media debe ser mayor que 0.")
    rng = rng or random

    filas = []
    for i in range(1, n + 1):
        r = rng.random()
        valor = -media * math.log(1 - r)
        filas.append({"i": i, "r": r, "valor": valor})

    valores = [f["valor"] for f in filas]
    resumen = {
        "n": n,
        "media_teorica": media,
        "media_simulada": sum(valores) / n,
        "minimo": min(valores),
        "maximo": max(valores),
    }
    return filas, resumen


def generar_k_erlang(n, k, media, rng=None):
    """
    Genera 'n' valores de una variable K-Erlang (Erlang de 'k' fases,
    cada una exponencial de media 'media/k', por lo que la media total
    de la Erlang es 'media'), mediante la inversa de la distribución
    Gamma (forma = k, escala = media/k):

        ri = RAND()
        X  = GAMMAINV(ri, k, media/k)
    """
    if n < 1:
        raise ValueError("La cantidad de números debe ser al menos 1.")
    if k <= 0:
        raise ValueError("K debe ser mayor que 0.")
    if media <= 0:
        raise ValueError("La media debe ser mayor que 0.")
    rng = rng or random

    escala = media / k
    filas = []
    for i in range(1, n + 1):
        r = rng.random()
        valor = stats.gamma.ppf(r, k, scale=escala)
        filas.append({"i": i, "r": r, "valor": valor})

    valores = [f["valor"] for f in filas]
    resumen = {
        "n": n,
        "k": k,
        "media_teorica": media,
        "media_simulada": sum(valores) / n,
        "minimo": min(valores),
        "maximo": max(valores),
    }
    return filas, resumen


def generar_k_erlang_y_exponencial(n, k, media, rng=None):
    """
    Genera, fila por fila, un valor K-Erlang y un valor Exponencial
    (cada uno con su propio ri = RAND() independiente), igual que las
    columnas H y J de la hoja de cálculo.
    """
    filas_erlang, resumen_erlang = generar_k_erlang(n, k, media, rng=rng)
    filas_exp, resumen_exp = generar_exponencial(n, media, rng=rng)

    filas = []
    for fe, fx in zip(filas_erlang, filas_exp):
        filas.append({
            "i": fe["i"],
            "r_erlang": fe["r"], "erlang": fe["valor"],
            "r_exp": fx["r"], "exponencial": fx["valor"],
        })

    return filas, {"erlang": resumen_erlang, "exponencial": resumen_exp}


# ============================================================
# 9) SIMULACIÓN MONTE CARLO DE JUEGOS DE AZAR: RULETA
# ============================================================

# Ruleta americana: 38 casilleros (00, 0, 1..36), cada uno con probabilidad 1/38,
# igual que en la Hoja 3 del Excel.
_NUMEROS_RULETA = ["00", "0"] + [str(i) for i in range(1, 37)]


def _clasificar_numero_ruleta(numero):
    """Clasifica un número de ruleta en par/impar, docena y mitad,
    igual que las tablas auxiliares de la hoja de cálculo."""
    if numero in ("00", "0"):
        return {"par_impar": "-", "docena": "-", "mitad": "-"}
    n = int(numero)
    par_impar = "PAR" if n % 2 == 0 else "IMPAR"
    if 1 <= n <= 12:
        docena = "Primera Docena"
    elif 13 <= n <= 24:
        docena = "Segunda Docena"
    else:
        docena = "Tercera Docena"
    mitad = "1-18" if 1 <= n <= 18 else "19-36"
    return {"par_impar": par_impar, "docena": docena, "mitad": mitad}


def tabla_ruleta():
    """Construye la tabla de probabilidades y límites acumulados de la
    ruleta (columnas 'Resultado, Nº, Probabilidad, límite menor, límite
    superior' de la hoja de cálculo)."""
    prob = 1 / 38
    filas = []
    acumulado = 0.0
    for idx, numero in enumerate(_NUMEROS_RULETA, start=1):
        li = acumulado
        acumulado += prob
        filas.append({"num_orden": idx, "numero": numero, "prob": prob,
                       "li": li, "ls": acumulado})
    filas[-1]["ls"] = 1.0
    return filas


def girar_ruleta(rng=None):
    """Simula un giro de ruleta: genera ri = RAND() y busca en qué intervalo
    acumulado cae (igual que la fórmula =VLOOKUP(RAND(), ..., 3) del Excel)."""
    rng = rng or random
    tabla = tabla_ruleta()
    r = rng.random()
    resultado = tabla[-1]["numero"]
    for fila in tabla:
        if fila["li"] <= r < fila["ls"]:
            resultado = fila["numero"]
            break
    info = _clasificar_numero_ruleta(resultado)
    return {"r": r, "numero": resultado, **info}


def simular_ruleta(n_tiradas, rng=None):
    """Simula n_tiradas giros de la ruleta y arma también un resumen de
    frecuencias (por número, por par/impar y por docena)."""
    if n_tiradas < 1:
        raise ValueError("La cantidad de tiradas debe ser al menos 1.")
    rng = rng or random

    tiradas = [girar_ruleta(rng) for _ in range(n_tiradas)]

    frecuencia_numero = {num: 0 for num in _NUMEROS_RULETA}
    frecuencia_par_impar = {"PAR": 0, "IMPAR": 0}
    frecuencia_docena = {"Primera Docena": 0, "Segunda Docena": 0, "Tercera Docena": 0}

    for t in tiradas:
        frecuencia_numero[t["numero"]] += 1
        if t["par_impar"] in frecuencia_par_impar:
            frecuencia_par_impar[t["par_impar"]] += 1
        if t["docena"] in frecuencia_docena:
            frecuencia_docena[t["docena"]] += 1

    resumen = {
        "n_tiradas": n_tiradas,
        "frecuencia_numero": frecuencia_numero,
        "frecuencia_par_impar": frecuencia_par_impar,
        "frecuencia_docena": frecuencia_docena,
    }
    return tiradas, resumen


# ============================================================
# 10) JUEGO DE LA VIDA (AUTÓMATA CELULAR)
# ============================================================
#
# Se implementan dos reglas de evolución sobre una matriz de 0s y 1s,
# usando el entorno de Moore (las 8 celdas vecinas, sin envolver bordes):
#
# a) REGLA DEL EJERCICIO ("contagio", tal como en la hoja de cálculo):
#      - Si la célula está en estado 1, permanece en 1 sin importar
#        el estado de sus vecinas.
#      - Si la célula está en estado 0, se suman los estados (0/1) de
#        sus 8 vecinas; si esa suma es 1 o 2, la célula pasa a 1;
#        en cualquier otro caso permanece en 0.
#    (Fórmula de la hoja: =SI(celda=1;1;SI(O(suma_vecinas=1;suma_vecinas=2);1;0)))
#    Es una regla "monótona": una célula viva nunca muere, por lo que
#    el tablero tiende a llenarse de unos con el tiempo.
#
# b) REGLA CLÁSICA DE CONWAY (la versión original y más conocida del
#    "Juego de la Vida"), incluida como modo alternativo para comparar:
#      - Una célula viva sobrevive si tiene 2 o 3 vecinas vivas.
#      - Una célula muerta nace (se activa) si tiene exactamente 3
#        vecinas vivas.
#      - En cualquier otro caso, la célula muere o sigue muerta.

def tablero_vacio(filas, columnas):
    """Crea una matriz de 'filas' x 'columnas' llena de ceros (todo muerto)."""
    return [[0] * columnas for _ in range(filas)]


def tablero_aleatorio(filas, columnas, probabilidad=0.25, rng=None):
    """Crea una matriz de 'filas' x 'columnas' con células vivas (1) de forma
    aleatoria, con la probabilidad indicada para cada celda."""
    rng = rng or random
    return [[1 if rng.random() < probabilidad else 0 for _ in range(columnas)]
            for _ in range(filas)]


def contar_vecinos_vivos(tablero, i, j):
    """Cuenta cuántas de las 8 celdas vecinas (entorno de Moore) están vivas.
    Las celdas fuera del tablero (bordes) se consideran muertas (no envuelve)."""
    filas = len(tablero)
    columnas = len(tablero[0]) if filas else 0
    total = 0
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if di == 0 and dj == 0:
                continue
            ni, nj = i + di, j + dj
            if 0 <= ni < filas and 0 <= nj < columnas:
                total += tablero[ni][nj]
    return total


def siguiente_generacion_contagio(tablero):
    """Calcula la siguiente generación con la regla del ejercicio (ver arriba):
    una célula viva sigue viva siempre; una célula muerta se activa si tiene
    1 o 2 vecinas vivas."""
    filas = len(tablero)
    columnas = len(tablero[0]) if filas else 0
    nuevo = tablero_vacio(filas, columnas)
    for i in range(filas):
        for j in range(columnas):
            if tablero[i][j] == 1:
                nuevo[i][j] = 1
            else:
                vecinos = contar_vecinos_vivos(tablero, i, j)
                nuevo[i][j] = 1 if vecinos in (1, 2) else 0
    return nuevo


def siguiente_generacion_conway(tablero):
    """Calcula la siguiente generación con la regla clásica de Conway:
    sobrevive con 2 o 3 vecinas vivas; nace con exactamente 3 vecinas vivas."""
    filas = len(tablero)
    columnas = len(tablero[0]) if filas else 0
    nuevo = tablero_vacio(filas, columnas)
    for i in range(filas):
        for j in range(columnas):
            vecinos = contar_vecinos_vivos(tablero, i, j)
            if tablero[i][j] == 1:
                nuevo[i][j] = 1 if vecinos in (2, 3) else 0
            else:
                nuevo[i][j] = 1 if vecinos == 3 else 0
    return nuevo


def siguiente_generacion(tablero, regla="contagio"):
    """Punto de entrada único: aplica la regla indicada ('contagio' o
    'conway') y devuelve la nueva matriz."""
    if regla == "conway":
        return siguiente_generacion_conway(tablero)
    return siguiente_generacion_contagio(tablero)


def contar_vivas(tablero):
    """Cuenta cuántas células están vivas (en 1) en todo el tablero."""
    return sum(sum(fila) for fila in tablero)


# Patrones de ejemplo, como listas de coordenadas (fila, columna) relativas
# a una esquina superior izquierda (0, 0), para insertar de un clic.
PATRONES_JUEGO_VIDA = {
    "Semilla del ejercicio (Excel)": [(1, 2), (1, 3)],
    "Planeador (Glider - Conway)": [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)],
    "Bloque (still life - Conway)": [(0, 0), (0, 1), (1, 0), (1, 1)],
    "Oscilador (Blinker - Conway)": [(0, 0), (0, 1), (0, 2)],
}


def insertar_patron(tablero, patron, fila0=0, columna0=0):
    """Activa (pone en 1) las celdas del patrón dado, desplazadas a partir
    de (fila0, columna0). Ignora silenciosamente las celdas que caigan
    fuera del tablero."""
    filas = len(tablero)
    columnas = len(tablero[0]) if filas else 0
    for di, dj in patron:
        i, j = fila0 + di, columna0 + dj
        if 0 <= i < filas and 0 <= j < columnas:
            tablero[i][j] = 1
    return tablero


# ============================================================
# 11) MODELO LOTKA-VOLTERRA APLICADO A BOLIVIA (DÓLARES VS PRESIÓN)
# ============================================================
#
# Adaptación del clásico modelo depredador-presa a una analogía
# económica:
#   x = disponibilidad de dólares
#   y = presión económica/cambiaria
#
#   dx/dt = alpha*x - beta*x*y
#   dy/dt = delta*x*y - gamma*y
#
# alpha : tasa de "reproducción" (entrada) de dólares
# beta  : efecto de la presión sobre la disponibilidad de dólares
# delta : efecto de la disponibilidad de dólares sobre el crecimiento
#         de la presión
# gamma : tasa de "estabilización" (caída natural) de la presión
#
# El punto de equilibrio no trivial es:
#   x* = gamma / delta      (dólares)
#   y* = alpha / beta       (presión)

def modelo_lotka_volterra_bolivia(y, t, alpha, beta, delta, gamma):
    """Sistema de ecuaciones diferenciales del modelo (para usarse con
    scipy.integrate.odeint)."""
    dolares, presion = y
    ddolares_dt = alpha * dolares - beta * dolares * presion
    dpresion_dt = delta * dolares * presion - gamma * presion
    return [ddolares_dt, dpresion_dt]


def resolver_lotka_volterra_bolivia(alpha, beta, delta, gamma,
                                     dolares0, presion0, tiempo_final, puntos=1000):
    """
    Resuelve el sistema de ecuaciones diferenciales para el modelo
    Lotka-Volterra aplicado a Bolivia, y devuelve la serie de tiempo,
    las trayectorias de ambas variables y el punto de equilibrio.
    """
    if alpha <= 0 or beta <= 0 or delta <= 0 or gamma <= 0:
        raise ValueError("alpha, beta, delta y gamma deben ser mayores que 0.")
    if dolares0 < 0 or presion0 < 0:
        raise ValueError("Los valores iniciales no pueden ser negativos.")
    if tiempo_final <= 0:
        raise ValueError("El tiempo final debe ser mayor que 0.")

    t = np.linspace(0, tiempo_final, puntos)
    y0 = [dolares0, presion0]

    solucion = odeint(modelo_lotka_volterra_bolivia, y0, t, args=(alpha, beta, delta, gamma))

    dolares = solucion[:, 0]
    presion = solucion[:, 1]

    equilibrio_x = gamma / delta
    equilibrio_y = alpha / beta

    return {
        "t": t,
        "dolares": dolares,
        "presion": presion,
        "equilibrio_x": equilibrio_x,
        "equilibrio_y": equilibrio_y,
        "alpha": alpha, "beta": beta, "delta": delta, "gamma": gamma,
        "dolares0": dolares0, "presion0": presion0, "tiempo_final": tiempo_final,
    }
