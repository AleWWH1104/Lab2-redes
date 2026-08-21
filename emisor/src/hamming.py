"""
Hamming(7,4) - Código corrector de errores.
Toma 4 bits de datos, añade 3 de paridad, total 7 bits.
Puede detectar Y corregir 1 error en esos 7 bits.
"""

def encode_hamming(data_bits):
    """
    Codifica 4 bits de datos usando Hamming(7,4).

    Posiciones en el código Hamming (1-indexed):
    1 → p1 (paridad)
    2 → p2 (paridad)
    3 → d1 (datos)
    4 → p3 (paridad)
    5 → d2 (datos)
    6 → d3 (datos)
    7 → d4 (datos)

    Args:
        data_bits: lista de 4 bits [d1, d2, d3, d4]

    Returns:
        lista de 7 bits (incluyendo paridades)
    """
    if len(data_bits) != 4:
        raise ValueError("Hamming(7,4) necesita exactamente 4 bits de datos")

    # Extraer datos
    d1, d2, d3, d4 = data_bits

    # Calcular paridades (paridad par = 0 si cantidad de 1s es par)
    p1 = (d1 + d2 + d4) % 2  # cubre posiciones 1, 3, 5, 7
    p2 = (d1 + d3 + d4) % 2  # cubre posiciones 2, 3, 6, 7
    p3 = (d2 + d3 + d4) % 2  # cubre posiciones 4, 5, 6, 7

    # Construir trama: [p1, p2, d1, p3, d2, d3, d4]
    codeword = [p1, p2, d1, p3, d2, d3, d4]
    return codeword


def decode_hamming(codeword):
    """
    Decodifica Hamming(7,4), detecta y corrige 1 error automáticamente.

    Args:
        codeword: lista de 7 bits (posiblemente con 1 error)

    Returns:
        (datos_corregidos, error_corregido)
        - datos_corregidos: lista de 4 bits [d1, d2, d3, d4]
        - error_corregido: posición del bit que se corrigió (0 si sin error)
    """
    if len(codeword) != 7:
        raise ValueError("Hamming(7,4) decodifica exactamente 7 bits")

    # Recalcular paridades basadas en lo que recibimos
    p1 = (codeword[0] + codeword[2] + codeword[4] + codeword[6]) % 2
    p2 = (codeword[1] + codeword[2] + codeword[5] + codeword[6]) % 2
    p3 = (codeword[3] + codeword[4] + codeword[5] + codeword[6]) % 2

    # El síndrome indica la posición del error (1-indexed)
    # Si es 0, no hay error
    syndrome = p1 * 1 + p2 * 2 + p3 * 4

    corrected = codeword[:]
    if syndrome != 0:
        # Hay error en la posición 'syndrome' (convertir a 0-indexed)
        error_pos = syndrome - 1
        corrected[error_pos] = 1 - corrected[error_pos]

    # Extraer datos: posiciones 3, 5, 6, 7 (índices 2, 4, 5, 6)
    data = [corrected[2], corrected[4], corrected[5], corrected[6]]

    return data, syndrome


if __name__ == "__main__":
    # Test simple
    print("=== Test Hamming(7,4) ===")

    # Datos originales
    datos = [1, 0, 1, 1]
    print(f"Datos originales: {datos}")

    # Codificar
    encoded = encode_hamming(datos)
    print(f"Codificado (7 bits): {encoded}")

    # Simular error en posición 2
    corrupted = encoded[:]
    corrupted[2] = 1 - corrupted[2]
    print(f"Con error en pos 3: {corrupted}")

    # Decodificar y corregir
    decoded, error_pos = decode_hamming(corrupted)
    print(f"Decodificado: {decoded}")
    print(f"Error detectado en posición: {error_pos}")
    print(f"¿Recuperó correctamente? {decoded == datos}")
