"""
Pruebas automatizadas del laboratorio 2.

Envia tramas reales por socket al receptor Java, variando tamano del mensaje,
probabilidad de error, algoritmo y tamano de bloque. Escribe un CSV que despues
consume generar_graficas.py.

Requiere el receptor corriendo, de preferencia en modo silencioso:

    cd receptor
    java -cp bin Main -s
"""

import argparse
import csv
import os
import random
import socket
import sys
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "emisor", "src"))

import config
import trama
from main import aplicar_ruido, texto_a_binario

SALIDA = os.path.join(RAIZ, "pruebas", "resultados", "pruebas.csv")

# Palabras primero, frases cortas despues. Longitudes crecientes en caracteres.
MENSAJES = [
    ("palabra", "sol"),
    ("palabra", "amigas"),
    ("palabra", "universidad"),
    ("frase", "viaje con amigas"),
    ("frase", "vacaciones con amigas"),
    ("frase", "viajes con amigas en agosto"),
    ("frase", "redes en la universidad del valle"),
]

TASAS = [0, 1 / 1000, 1 / 500, 1 / 200, 1 / 100, 1 / 50, 1 / 20, 1 / 10]

CONFIGURACIONES = [
    ("hamming", 4),
    ("hamming", 8),
    ("hamming", 16),
    ("hamming", 0),
    ("fletcher", 8),
    ("fletcher", 16),
    ("fletcher", 32),
]

COLUMNAS = [
    "categoria", "mensaje", "chars", "bits_mensaje",
    "algoritmo", "bloque", "configuracion",
    "tasa_error", "repeticion",
    "bits_payload", "overhead_pct", "bits_trama", "bits_alterados",
    "estado", "corregidos", "detecto_error", "entregado_correcto",
    "mensaje_recuperado",
]


def etiqueta(algoritmo, bloque):
    if algoritmo == "hamming" and bloque == 0:
        return "hamming global"
    return f"{algoritmo} {bloque}"


def enviar(mensaje_trama, host, puerto):
    with socket.create_connection((host, puerto), timeout=10) as cliente:
        cliente.sendall((mensaje_trama + "\n").encode("ascii"))
        cliente.shutdown(socket.SHUT_WR)
        partes = []
        while True:
            datos = cliente.recv(4096)
            if not datos:
                break
            partes.append(datos)
    return b"".join(partes).decode("utf-8").strip()


def interpretar(respuesta, mensaje_original):
    """Devuelve (estado, corregidos, detecto_error, entregado_correcto, recuperado)."""
    campos = respuesta.split("|", 4)
    estado = campos[0] if campos else ""

    if estado == "OK" and len(campos) == 5:
        recuperado = campos[4]
        return "OK", int(campos[3]), False, recuperado == mensaje_original, recuperado

    if estado == "ERROR":
        return "ERROR", 0, True, False, ""

    return "DESCONOCIDO", 0, False, False, respuesta


def una_prueba(categoria, mensaje, algoritmo, bloque, tasa, repeticion, rng, host, puerto):
    binario = texto_a_binario(mensaje)
    payload = trama.calcular_integridad(binario, algoritmo, bloque)
    payload_ruidoso, alterados = aplicar_ruido(payload, tasa, rng)
    mensaje_trama = trama.construir(algoritmo, bloque, len(binario), payload_ruidoso)

    respuesta = enviar(mensaje_trama, host, puerto)
    estado, corregidos, detecto, correcto, recuperado = interpretar(respuesta, mensaje)

    return {
        "categoria": categoria,
        "mensaje": mensaje,
        "chars": len(mensaje),
        "bits_mensaje": len(binario),
        "algoritmo": algoritmo,
        "bloque": bloque,
        "configuracion": etiqueta(algoritmo, bloque),
        "tasa_error": tasa,
        "repeticion": repeticion,
        "bits_payload": len(payload),
        "overhead_pct": (len(payload) / len(binario) - 1) * 100,
        "bits_trama": len(mensaje_trama),
        "bits_alterados": alterados,
        "estado": estado,
        "corregidos": corregidos,
        "detecto_error": detecto,
        "entregado_correcto": correcto,
        "mensaje_recuperado": recuperado,
    }


def main():
    parser = argparse.ArgumentParser(description="Pruebas automatizadas del laboratorio 2")
    parser.add_argument("--repeticiones", type=int, default=15,
                        help="corridas por combinacion (default 15)")
    parser.add_argument("--semilla", type=int, default=42)
    parser.add_argument("--host", default=config.HOST)
    parser.add_argument("--puerto", type=int, default=config.PUERTO)
    parser.add_argument("--salida", default=SALIDA)
    args = parser.parse_args()

    combinaciones = len(MENSAJES) * len(TASAS) * len(CONFIGURACIONES)
    total = combinaciones * args.repeticiones

    print(f"receptor: {args.host}:{args.puerto}")
    print(f"mensajes: {len(MENSAJES)}  tasas: {len(TASAS)}  "
          f"configuraciones: {len(CONFIGURACIONES)}  repeticiones: {args.repeticiones}")
    print(f"envios totales: {total}")
    print()

    try:
        enviar(trama.construir("hamming", 8, 8, trama.calcular_integridad("01000001", "hamming", 8)),
               args.host, args.puerto)
    except OSError as e:
        print(f"No se pudo contactar al receptor en {args.host}:{args.puerto}: {e}")
        print("Levantalo primero:  cd receptor && java -cp bin Main -s")
        sys.exit(1)

    rng = random.Random(args.semilla)
    filas = []
    hechas = 0
    inicio = time.time()

    for algoritmo, bloque in CONFIGURACIONES:
        for categoria, mensaje in MENSAJES:
            for tasa in TASAS:
                for repeticion in range(args.repeticiones):
                    try:
                        filas.append(una_prueba(categoria, mensaje, algoritmo, bloque,
                                                tasa, repeticion, rng, args.host, args.puerto))
                    except OSError as e:
                        print(f"\nFallo de socket en {etiqueta(algoritmo, bloque)}: {e}")
                        print("Se guarda lo acumulado hasta aqui.")
                        guardar(filas, args.salida)
                        sys.exit(1)
                    hechas += 1

        pct = hechas / total * 100
        print(f"{etiqueta(algoritmo, bloque):<16} {hechas:>6}/{total}  {pct:5.1f}%")

    print(f"\ntiempo: {time.time() - inicio:.1f} s")
    guardar(filas, args.salida)
    resumen(filas)


def guardar(filas, salida):
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    with open(salida, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS)
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"resultados: {salida}  ({len(filas)} filas)")


def resumen(filas):
    print()
    print(f"{'configuracion':<16} {'overhead':>9} {'correcto':>9} {'detectado':>10} {'silencioso':>11}")

    for algoritmo, bloque in CONFIGURACIONES:
        nombre = etiqueta(algoritmo, bloque)
        grupo = [f for f in filas if f["configuracion"] == nombre]
        if not grupo:
            continue

        n = len(grupo)
        overhead = sum(f["overhead_pct"] for f in grupo) / n
        correctos = sum(1 for f in grupo if f["entregado_correcto"])
        detectados = sum(1 for f in grupo if f["detecto_error"])
        # Entregado como bueno pero con el texto alterado: el peor caso
        silenciosos = sum(1 for f in grupo
                          if not f["entregado_correcto"] and not f["detecto_error"])

        print(f"{nombre:<16} {overhead:>8.1f}% {correctos / n:>8.1%} "
              f"{detectados / n:>9.1%} {silenciosos / n:>10.1%}")


if __name__ == "__main__":
    main()
