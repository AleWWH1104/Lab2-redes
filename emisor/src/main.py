"""
EMISOR - Cliente de socket TCP
Aplicación de redes Laboratorio 2: Hamming + Fletcher

Flujo:
1. Pedir mensaje al usuario
2. Convertir a binario (Capa Presentación)
3. Aplicar Hamming(7,4) (Capa Enlace)
4. Aplicar ruido (Capa Ruido)
5. Enviar por socket (Capa Transmisión)
"""

import socket
import random
import sys
from hamming import encode_hamming

# ============================================================================
# CAPA APLICACIÓN - Interfaz con usuario
# ============================================================================

def solicitar_mensaje():
    """Pide texto al usuario."""
    msg = input("Ingresá el mensaje a enviar: ").strip()
    if not msg:
        print("Mensaje vacío. Saliendo.")
        sys.exit(1)
    return msg


def solicitar_tasa_error():
    """Pide tasa de error como fracción (ej: 1/100) o decimal (ej: 0.01)."""
    while True:
        try:
            entrada = input("Tasa de error (ej: 1/100, 0.01, o 0 sin error): ").strip()

            # Intenta como fracción primero
            if "/" in entrada:
                partes = entrada.split("/")
                if len(partes) == 2:
                    num, den = int(partes[0]), int(partes[1])
                    if den == 0:
                        print("Denominador no puede ser 0.")
                        continue
                    return num / den

            # Sino intenta como decimal
            return float(entrada)
        except (ValueError, IndexError):
            print("Ingresá fracción (1/100) o decimal (0.01)")


# ============================================================================
# CAPA PRESENTACIÓN - Conversión de datos
# ============================================================================

def texto_a_binario(mensaje):
    """Convierte texto a binario (ASCII 8 bits por carácter)."""
    binario = ""
    for char in mensaje:
        # ASCII a 8 bits
        binario += format(ord(char), "08b")
    return binario


def binario_a_texto(binario):
    """Convierte binario a texto (8 bits por carácter)."""
    texto = ""
    for i in range(0, len(binario), 8):
        byte = binario[i:i+8]
        if len(byte) == 8:
            texto += chr(int(byte, 2))
    return texto


# ============================================================================
# CAPA ENLACE - Codificación (Hamming)
# ============================================================================

def aplicar_hamming_al_mensaje(binario):
    """
    Aplica Hamming(7,4) al mensaje completo.
    Divide en bloques de 4 bits y codifica cada uno.

    Returns:
        (hamming_bits, positions_info) para reconstruir en receptor
    """
    hamming_bits = ""

    # Procesar de 4 en 4 bits
    for i in range(0, len(binario), 4):
        bloque = binario[i:i+4]

        # Si el último bloque es menor de 4 bits, rellenamos con 0
        if len(bloque) < 4:
            bloque = bloque + "0" * (4 - len(bloque))

        # Convertir a lista de ints
        datos = [int(b) for b in bloque]

        # Codificar con Hamming
        codeword = encode_hamming(datos)

        # Agregar a la trama (7 bits)
        hamming_bits += "".join(map(str, codeword))

    return hamming_bits


# ============================================================================
# CAPA RUIDO - Introducir errores
# ============================================================================

def aplicar_ruido(binario, tasa_error):
    """
    Introduce errores aleatorios en la trama.
    Cada bit tiene probabilidad 'tasa_error' de voltearse.
    """
    ruido = list(binario)
    errores_introducidos = 0

    for i in range(len(ruido)):
        if random.random() < tasa_error:
            ruido[i] = "0" if ruido[i] == "1" else "1"
            errores_introducidos += 1

    return "".join(ruido), errores_introducidos


# ============================================================================
# CAPA TRANSMISIÓN - Socket TCP
# ============================================================================

def construir_trama(longitud_original, hamming_bits, tasa_error_str):
    """
    Arma la trama completa para enviar.

    Formato:
    [LONG_MSG (16 bits fixed)] + [HAMMING_BITS] + [TASA_ERROR (string)]

    Args:
        longitud_original: cantidad de bits del mensaje original
        hamming_bits: mensaje codificado con Hamming
        tasa_error_str: string como "0.01"

    Returns:
        string con la trama completa (binario + metadata)
    """
    long_bin = format(longitud_original, "016b")  # 16 bits fixed (permite hasta 65535 bits)
    trama = long_bin + hamming_bits + "|" + tasa_error_str
    return trama


def enviar_por_socket(trama, host="127.0.0.1", puerto=5000):
    """
    Conecta al receptor y envía la trama.

    Args:
        trama: string con datos a enviar
        host: IP del receptor
        puerto: puerto donde escucha el receptor
    """
    try:
        socket_cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        print(f"Conectando a {host}:{puerto}...")
        socket_cliente.connect((host, puerto))
        print("✓ Conectado al receptor.")

        # Enviar la trama (como bytes)
        socket_cliente.send(trama.encode("utf-8"))
        print("✓ Trama enviada.")

        # Esperar respuesta del receptor
        respuesta = socket_cliente.recv(1024).decode("utf-8")
        print(f"\nRespuesta del receptor:\n{respuesta}")

        socket_cliente.close()

    except ConnectionRefusedError:
        print(f"ERROR: No se pudo conectar a {host}:{puerto}")
        print("¿El receptor está corriendo?")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR en socket: {e}")
        sys.exit(1)


# ============================================================================
# MAIN - Orquestación del flujo
# ============================================================================

def main():
    print("=" * 60)
    print("EMISOR - Laboratorio 2 de Redes (Hamming)")
    print("=" * 60)

    # CAPA APLICACIÓN
    mensaje = solicitar_mensaje()
    tasa_error = solicitar_tasa_error()

    print(f"\nMensaje: '{mensaje}'")
    print(f"Tasa de error: {tasa_error}")

    # CAPA PRESENTACIÓN
    binario = texto_a_binario(mensaje)
    longitud_original = len(binario)
    print(f"\n[PRESENTACIÓN] Binario: {binario} ({longitud_original} bits)")

    # CAPA ENLACE
    hamming_bits = aplicar_hamming_al_mensaje(binario)
    print(f"[ENLACE] Con Hamming: {len(hamming_bits)} bits")

    # CAPA RUIDO
    hamming_ruidoso, errores = aplicar_ruido(hamming_bits, tasa_error)
    print(f"[RUIDO] Errores introducidos: {errores} de {len(hamming_bits)} bits")

    # CAPA TRANSMISIÓN
    trama = construir_trama(longitud_original, hamming_ruidoso, f"{tasa_error:.4f}")
    print(f"\n[TRANSMISIÓN] Trama lista ({len(trama)} caracteres)")
    print(f"Primeros 50 chars: {trama[:50]}...")

    # Enviar
    enviar_por_socket(trama)


if __name__ == "__main__":
    main()
