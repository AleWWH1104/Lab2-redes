"""Codigo de Hamming (n, m) con (m + r + 1) <= 2^r, aplicado por bloques."""


def calcular_r(m):
    r = 1
    while m + r + 1 > (1 << r):
        r += 1
    return r


def _es_potencia_de_dos(pos):
    return pos & (pos - 1) == 0


def codificar_bloque(data_bits):
    """m bits de datos -> n = m + r bits, paridades en posiciones potencia de 2."""
    m = len(data_bits)
    if m == 0:
        raise ValueError("El bloque de datos no puede estar vacio")

    r = calcular_r(m)
    n = m + r
    code = [0] * (n + 1)  # 1-indexado, code[0] no se usa

    idx = 0
    for pos in range(1, n + 1):
        if not _es_potencia_de_dos(pos):
            code[pos] = data_bits[idx]
            idx += 1

    # Paridad par: cada bit se elige para que el XOR de su grupo sea 0
    for j in range(r):
        p = 1 << j
        xor = 0
        for pos in range(1, n + 1):
            if pos != p and (pos & p):
                xor ^= code[pos]
        code[p] = xor

    return code[1:]


def decodificar_bloque(codeword):
    """Devuelve (data_bits, sindrome). Sindrome 0 = sin error, si no la posicion."""
    n = len(codeword)
    bits = [0] + list(codeword)

    r = 0
    while (1 << r) <= n:
        r += 1

    sindrome = 0
    for j in range(r):
        p = 1 << j
        if p > n:
            break
        xor = 0
        for pos in range(1, n + 1):
            if pos & p:
                xor ^= bits[pos]
        if xor:
            sindrome += p

    if sindrome != 0 and sindrome <= n:
        bits[sindrome] ^= 1

    datos = [bits[pos] for pos in range(1, n + 1) if not _es_potencia_de_dos(pos)]
    return datos, sindrome


def codificar(binario, m):
    """Aplica Hamming por bloques de m bits. El ultimo bloque se rellena con ceros."""
    if m <= 0:
        raise ValueError("m debe ser mayor que 0")

    partes = []
    for i in range(0, len(binario), m):
        bloque = binario[i:i + m].ljust(m, "0")
        datos = [int(b) for b in bloque]
        partes.append("".join(str(b) for b in codificar_bloque(datos)))

    return "".join(partes)


def bits_por_bloque(m):
    return m + calcular_r(m)


def encode_hamming(data_bits):
    if len(data_bits) != 4:
        raise ValueError("Hamming(7,4) necesita exactamente 4 bits de datos")
    return codificar_bloque(data_bits)


def decode_hamming(codeword):
    if len(codeword) != 7:
        raise ValueError("Hamming(7,4) decodifica exactamente 7 bits")
    return decodificar_bloque(codeword)


if __name__ == "__main__":
    print("m    r    n    comprobacion")
    for m in (4, 8, 16, 32, 64):
        r = calcular_r(m)
        print(f"{m:<4} {r:<4} {m + r:<4} {m}+{r}+1 = {m + r + 1} <= 2^{r} = {1 << r}")

    print()
    for m in (4, 8, 16):
        datos = [(i * 7 + 3) % 2 for i in range(m)]
        code = codificar_bloque(datos)
        fallas = 0

        for pos in range(len(code)):
            corrupto = code[:]
            corrupto[pos] ^= 1
            recuperado, sindrome = decodificar_bloque(corrupto)
            if recuperado != datos or sindrome != pos + 1:
                fallas += 1

        limpio, sindrome = decodificar_bloque(code)
        if limpio != datos or sindrome != 0:
            fallas += 1

        estado = "ok" if fallas == 0 else f"{fallas} fallas"
        print(f"m={m:<3} n={len(code):<3} correccion de 1 bit: {estado}")

    print()
    binario = "".join(format(ord(c), "08b") for c in "Hola")
    for m in (4, 8, 16):
        codificado = codificar(binario, m)
        overhead = (len(codificado) / len(binario) - 1) * 100
        print(f"m={m:<3} {len(binario)} bits -> {len(codificado)} bits, overhead {overhead:.1f}%")
