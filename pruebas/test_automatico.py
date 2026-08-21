"""
Script de pruebas automatizado para Laboratorio 2.

Ejecuta múltiples pruebas variando:
- Mensaje (tamaño)
- Tasa de error

Genera CSV con resultados.
"""

import sys
import random
import csv
from datetime import datetime

# Agregar paths para importar módulos
sys.path.insert(0, '/Users/anggiequezada/Desktop/UVG/Redes/lab2-redes/Lab2-redes/emisor/src')
from hamming import encode_hamming, decode_hamming


def texto_a_binario(texto):
    """Convierte texto a binario."""
    return ''.join(format(ord(c), '08b') for c in texto)


def aplicar_hamming(binario):
    """Aplica Hamming(7,4) al binario."""
    hamming = ''
    for i in range(0, len(binario), 4):
        bloque = binario[i:i+4].ljust(4, '0')
        datos = [int(b) for b in bloque]
        codeword = encode_hamming(datos)
        hamming += ''.join(map(str, codeword))
    return hamming


def introducir_ruido(binario, tasa_error):
    """Introduce errores aleatorios."""
    ruido = list(binario)
    errores = 0
    for i in range(len(ruido)):
        if random.random() < tasa_error:
            ruido[i] = '0' if ruido[i] == '1' else '1'
            errores += 1
    return ''.join(ruido), errores


def decodificar_hamming(hamming_bits):
    """Decodifica Hamming y retorna datos + errores corregidos."""
    datos = ''
    errores_corregidos = 0
    for i in range(0, len(hamming_bits), 7):
        bloque = hamming_bits[i:i+7]
        if len(bloque) < 7:
            break
        codeword = [int(b) for b in bloque]
        datos_bloque, error_pos = decode_hamming(codeword)
        if error_pos != 0:
            errores_corregidos += 1
        datos += ''.join(map(str, datos_bloque))
    return datos, errores_corregidos


def binario_a_texto(binario):
    """Convierte binario a texto."""
    texto = ''
    for i in range(0, len(binario), 8):
        byte = binario[i:i+8]
        if len(byte) == 8:
            texto += chr(int(byte, 2))
    return texto


def prueba_completa(mensaje, tasa_error, seed=None):
    """
    Ejecuta una prueba completa.

    Returns:
        dict con resultados
    """
    if seed is not None:
        random.seed(seed)

    # Procesar
    binario = texto_a_binario(mensaje)
    hamming = aplicar_hamming(binario)
    hamming_ruidoso, errores_intro = introducir_ruido(hamming, tasa_error)

    # Decodificar
    datos_decodificados, errores_corregidos = decodificar_hamming(hamming_ruidoso)
    datos_decodificados = datos_decodificados[:len(binario)]

    # Recuperar texto
    texto_recuperado = binario_a_texto(datos_decodificados)

    # Calcular accuracy
    correcto = texto_recuperado == mensaje
    bits_perdidos = len(binario) - sum(1 for a, b in zip(binario, datos_decodificados) if a == b)

    return {
        'mensaje': mensaje,
        'longitud_chars': len(mensaje),
        'longitud_bits': len(binario),
        'tasa_error_teor': tasa_error,
        'errores_introducidos': errores_intro,
        'errores_corregidos': errores_corregidos,
        'bits_perdidos': bits_perdidos,
        'overhead_pct': (len(hamming) / len(binario) - 1) * 100,
        'mensaje_recuperado': texto_recuperado,
        'correcto': correcto,
    }


def main():
    print("=" * 70)
    print("PRUEBAS AUTOMATIZADAS - Laboratorio 2")
    print("=" * 70)

    # Configuración de pruebas
    mensajes = [
        "Hi",
        "test",
        "Hola Mundo",
        "Laboratorio de Redes",
        "Este es un mensaje mas largo para probar el comportamiento del sistema",
    ]

    tasas_error = [0.0, 0.01, 0.05, 0.1, 0.2, 0.3]

    resultados = []

    # Ejecutar pruebas
    total = len(mensajes) * len(tasas_error)
    actual = 0

    for mensaje in mensajes:
        for tasa in tasas_error:
            actual += 1
            print(f"\n[{actual}/{total}] Mensaje: '{mensaje[:30]}...' | Tasa error: {tasa:.1%}")

            resultado = prueba_completa(mensaje, tasa, seed=42)
            resultados.append(resultado)

            # Mostrar resultado
            status = "✅" if resultado['correcto'] else "❌"
            print(f"  {status} Errores intro: {resultado['errores_introducidos']:3d} | "
                  f"Corregidos: {resultado['errores_corregidos']:3d} | "
                  f"Perdidos: {resultado['bits_perdidos']:3d}")

    # Guardar a CSV
    csv_path = '/Users/anggiequezada/Desktop/UVG/Redes/lab2-redes/Lab2-redes/pruebas/resultados/pruebas.csv'

    try:
        with open(csv_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=resultados[0].keys())
            writer.writeheader()
            writer.writerows(resultados)
        print(f"\n✓ Resultados guardados en: {csv_path}")
    except Exception as e:
        print(f"\n✗ Error al guardar CSV: {e}")

    # Mostrar resumen
    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)

    total_pruebas = len(resultados)
    correctas = sum(1 for r in resultados if r['correcto'])
    tasa_exito = (correctas / total_pruebas) * 100

    print(f"Total pruebas: {total_pruebas}")
    print(f"Correctas: {correctas} ({tasa_exito:.1f}%)")
    print(f"Errores: {total_pruebas - correctas}")

    # Resumen por tasa de error
    print("\nPor tasa de error:")
    for tasa in tasas_error:
        pruebas_tasa = [r for r in resultados if r['tasa_error_teor'] == tasa]
        correctas_tasa = sum(1 for r in pruebas_tasa if r['correcto'])
        pct = (correctas_tasa / len(pruebas_tasa)) * 100 if pruebas_tasa else 0
        print(f"  {tasa:5.1%}: {correctas_tasa}/{len(pruebas_tasa)} correctas ({pct:5.1f}%)")


if __name__ == "__main__":
    main()
