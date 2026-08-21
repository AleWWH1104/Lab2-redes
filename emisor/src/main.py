"""Emisor: cliente TCP. Capas aplicacion, presentacion, enlace, ruido y transmision."""

import argparse
import random
import socket
import sys

import config
import trama


def solicitar_mensaje():
    msg = input("Mensaje: ").strip()
    if not msg:
        print("El mensaje no puede estar vacio.")
        sys.exit(1)
    return msg


def solicitar_algoritmo():
    while True:
        entrada = input("Algoritmo [hamming/fletcher]: ").strip().lower()
        if entrada in (trama.HAMMING, trama.FLETCHER):
            return entrada
        print("Opciones validas: hamming, fletcher")


def solicitar_bloque(algoritmo):
    if algoritmo == trama.HAMMING:
        opciones = trama.BLOQUES_HAMMING
        etiqueta = "Bits de datos por bloque [4/8/16, 0 = mensaje completo]: "
    else:
        opciones = trama.BLOQUES_FLETCHER
        etiqueta = "Tamano de bloque [8/16/32]: "

    while True:
        try:
            valor = int(input(etiqueta).strip())
            if valor in opciones:
                return valor
        except ValueError:
            pass
        print(f"Opciones validas: {', '.join(str(o) for o in opciones)}")


def parsear_tasa(entrada):
    entrada = entrada.strip()
    if "/" in entrada:
        num, den = entrada.split("/", 1)
        den = int(den)
        if den == 0:
            raise ValueError("denominador cero")
        return int(num) / den
    return float(entrada)


def solicitar_tasa_error():
    while True:
        try:
            tasa = parsear_tasa(input("Tasa de error [1/100, 0.01, 0]: "))
            if 0 <= tasa <= 1:
                return tasa
            print("La tasa debe estar entre 0 y 1.")
        except (ValueError, IndexError):
            print("Formato invalido. Use una fraccion (1/100) o un decimal (0.01).")


def texto_a_binario(mensaje):
    return "".join(format(ord(c), "08b") for c in mensaje)


def aplicar_ruido(binario, tasa_error, rng):
    bits = list(binario)
    errores = 0
    for i in range(len(bits)):
        if rng.random() < tasa_error:
            bits[i] = "0" if bits[i] == "1" else "1"
            errores += 1
    return "".join(bits), errores


def enviar_informacion(mensaje_trama, host, puerto):
    with socket.create_connection((host, puerto)) as cliente:
        cliente.sendall((mensaje_trama + "\n").encode("ascii"))
        cliente.shutdown(socket.SHUT_WR)

        partes = []
        while True:
            datos = cliente.recv(4096)
            if not datos:
                break
            partes.append(datos)

    return b"".join(partes).decode("utf-8").strip()


def mostrar_respuesta(respuesta):
    if not respuesta:
        print("El receptor cerro la conexion sin responder.")
        return

    campos = respuesta.split("|", 4)
    estado = campos[0]

    if estado == "OK" and len(campos) == 5:
        print(f"  estado: mensaje recuperado")
        print(f"  bits corregidos: {campos[3]}")
        print(f"  mensaje: {campos[4]}")
    elif estado == "ERROR" and len(campos) >= 4:
        print(f"  estado: error no corregible")
        print(f"  detalle: {campos[3]}")
    else:
        print(f"  {respuesta}")


def construir_argumentos():
    p = argparse.ArgumentParser(description="Emisor del laboratorio 2")
    p.add_argument("--mensaje")
    p.add_argument("--algoritmo", choices=[trama.HAMMING, trama.FLETCHER])
    p.add_argument("--bloque", type=int)
    p.add_argument("--tasa")
    # Los defaults salen del .env compartido; estos flags lo sobrescriben
    p.add_argument("--host", default=config.HOST)
    p.add_argument("--puerto", type=int, default=config.PUERTO)
    p.add_argument("--semilla", type=int, help="fija el ruido para repetir una prueba")
    return p.parse_args()


def main():
    args = construir_argumentos()

    mensaje = args.mensaje if args.mensaje is not None else solicitar_mensaje()
    algoritmo = args.algoritmo or solicitar_algoritmo()

    if args.bloque is not None:
        opciones = (trama.BLOQUES_HAMMING if algoritmo == trama.HAMMING
                    else trama.BLOQUES_FLETCHER)
        if args.bloque not in opciones:
            print(f"Bloque invalido para {algoritmo}. "
                  f"Opciones: {', '.join(str(o) for o in opciones)}")
            sys.exit(1)
        bloque = args.bloque
    else:
        bloque = solicitar_bloque(algoritmo)

    if args.tasa is not None:
        try:
            tasa_error = parsear_tasa(args.tasa)
        except (ValueError, IndexError):
            print("Tasa invalida.")
            sys.exit(1)
    else:
        tasa_error = solicitar_tasa_error()

    rng = random.Random(args.semilla)

    binario = texto_a_binario(mensaje)
    longitud = len(binario)

    try:
        payload = trama.calcular_integridad(binario, algoritmo, bloque)
        payload_ruidoso, errores = aplicar_ruido(payload, tasa_error, rng)
        mensaje_trama = trama.construir(algoritmo, bloque, longitud, payload_ruidoso)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    overhead = (len(payload) / longitud - 1) * 100

    print()
    print(f"mensaje: {mensaje}")
    print(f"algoritmo: {algoritmo}")
    print(f"bloque: {bloque if bloque != 0 else f'mensaje completo ({longitud})'}")
    print(f"tasa de error: {tasa_error}")
    print(f"bits del mensaje: {longitud}")
    print(f"bits del payload: {len(payload)} (overhead {overhead:.1f}%)")
    print(f"bits alterados por el ruido: {errores}")
    print(f"bits de la trama: {len(mensaje_trama)}")

    try:
        respuesta = enviar_informacion(mensaje_trama, args.host, args.puerto)
    except ConnectionRefusedError:
        print(f"\nNo hay un receptor escuchando en {args.host}:{args.puerto}.")
        sys.exit(1)
    except OSError as e:
        print(f"\nFallo de socket: {e}")
        sys.exit(1)

    print()
    print("respuesta del receptor:")
    mostrar_respuesta(respuesta)


if __name__ == "__main__":
    main()
