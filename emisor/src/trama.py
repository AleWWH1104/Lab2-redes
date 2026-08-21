"""
Formato de trama acordado entre emisor (Python) y receptor (Java).

    [2 bits ALGORITMO][2 bits BLOQUE][16 bits LONGITUD][PAYLOAD]

ALGORITMO  00 = Hamming, 01 = Fletcher
BLOQUE     Hamming:  00 = 4, 01 = 8, 10 = 16, 11 = mensaje completo
           Fletcher: 00 = 8, 01 = 16, 10 = 32
LONGITUD   bits del mensaje ASCII original, sin padding ni redundancia
PAYLOAD    Hamming:  codewords de n = m + r bits concatenados
           Fletcher: datos con padding + checksum de 2*bloque bits

El ruido se aplica solo al PAYLOAD: el header es metadata de transmision, no
parte de la trama que produce la capa de enlace.
"""

import hamming
import fletcher

HEADER_BITS = 20
LONGITUD_BITS = 16
MAX_LONGITUD = (1 << LONGITUD_BITS) - 1

HAMMING = "hamming"
FLETCHER = "fletcher"

CODIGO_ALGORITMO = {HAMMING: "00", FLETCHER: "01"}

CODIGO_BLOQUE = {
    HAMMING: {4: "00", 8: "01", 16: "10", 0: "11"},
    FLETCHER: {8: "00", 16: "01", 32: "10"},
}

BLOQUES_HAMMING = (4, 8, 16, 0)
BLOQUES_FLETCHER = fletcher.BLOQUES_VALIDOS


def calcular_integridad(binario, algoritmo, bloque):
    """Capa de enlace: devuelve el payload (datos + redundancia)."""
    if algoritmo == HAMMING:
        m = len(binario) if bloque == 0 else bloque
        return hamming.codificar(binario, m)

    if algoritmo == FLETCHER:
        datos, checksum = fletcher.codificar(binario, bloque)
        return datos + checksum

    raise ValueError(f"Algoritmo desconocido: {algoritmo}")


def construir(algoritmo, bloque, longitud_original, payload):
    if longitud_original > MAX_LONGITUD:
        raise ValueError(
            f"El mensaje excede {MAX_LONGITUD} bits ({MAX_LONGITUD // 8} caracteres)")

    try:
        cod_algoritmo = CODIGO_ALGORITMO[algoritmo]
        cod_bloque = CODIGO_BLOQUE[algoritmo][bloque]
    except KeyError:
        raise ValueError(f"Combinacion invalida: {algoritmo} con bloque {bloque}")

    return cod_algoritmo + cod_bloque + format(longitud_original, f"0{LONGITUD_BITS}b") + payload
