"""Fletcher checksum con bloques de 8, 16 o 32 bits. Solo detecta errores."""

BLOQUES_VALIDOS = (8, 16, 32)


def calcular_fletcher(binario, block_size):
    """Devuelve (sum1, sum2) sobre bloques de block_size bits, modulo 2^block_size - 1."""
    if block_size not in BLOQUES_VALIDOS:
        raise ValueError(f"Bloque invalido: {block_size}")
    if len(binario) % block_size != 0:
        raise ValueError("La cadena debe ser multiplo del tamano de bloque")

    mod = (1 << block_size) - 1
    sum1 = 0
    sum2 = 0

    for i in range(0, len(binario), block_size):
        valor = int(binario[i:i + block_size], 2)
        sum1 = (sum1 + valor) % mod
        sum2 = (sum2 + sum1) % mod

    return sum1, sum2


def aplicar_padding(binario, block_size):
    """Rellena con ceros hasta el siguiente multiplo del bloque, minimo un bloque."""
    if len(binario) == 0:
        return "0" * block_size
    resto = len(binario) % block_size
    if resto != 0:
        binario += "0" * (block_size - resto)
    return binario


def codificar(binario, block_size):
    """Devuelve (datos_con_padding, checksum) donde checksum mide 2*block_size bits."""
    datos = aplicar_padding(binario, block_size)
    sum1, sum2 = calcular_fletcher(datos, block_size)
    checksum = format(sum1, f"0{block_size}b") + format(sum2, f"0{block_size}b")
    return datos, checksum


def verificar(datos, checksum, block_size):
    sum1, sum2 = calcular_fletcher(datos, block_size)
    recv1 = int(checksum[:block_size], 2)
    recv2 = int(checksum[block_size:], 2)
    return sum1 == recv1 and sum2 == recv2


if __name__ == "__main__":
    binario = "".join(format(ord(c), "08b") for c in "Hola")

    for bloque in BLOQUES_VALIDOS:
        datos, checksum = codificar(binario, bloque)
        ok_limpio = verificar(datos, checksum, bloque)

        corrupto = list(datos)
        corrupto[0] = "1" if corrupto[0] == "0" else "0"
        ok_corrupto = verificar("".join(corrupto), checksum, bloque)

        print(f"bloque={bloque:<3} datos={len(datos):<3} checksum={len(checksum):<3} "
              f"limpio={'valido' if ok_limpio else 'invalido'} "
              f"1 bit alterado={'valido' if ok_corrupto else 'invalido'}")
