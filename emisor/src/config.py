"""Lee el .env compartido con el receptor, buscandolo hacia arriba desde este archivo."""

import os

HOST_POR_DEFECTO = "127.0.0.1"
PUERTO_POR_DEFECTO = 5000


def _buscar_env():
    directorio = os.path.dirname(os.path.abspath(__file__))
    for _ in range(4):
        candidato = os.path.join(directorio, ".env")
        if os.path.isfile(candidato):
            return candidato
        padre = os.path.dirname(directorio)
        if padre == directorio:
            break
        directorio = padre
    return None


def _cargar():
    valores = {}
    ruta = _buscar_env()
    if ruta is None:
        return valores

    with open(ruta, encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue
            clave, valor = linea.split("=", 1)
            valores[clave.strip()] = valor.strip()
    return valores


_VALORES = _cargar()


def get(clave, por_defecto):
    valor = _VALORES.get(clave)
    return valor if valor else por_defecto


def get_int(clave, por_defecto):
    try:
        return int(get(clave, por_defecto))
    except (TypeError, ValueError):
        print(f"Valor invalido para {clave} en .env, se usa {por_defecto}")
        return por_defecto


HOST = get("HOST", HOST_POR_DEFECTO)
PUERTO = get_int("PUERTO", PUERTO_POR_DEFECTO)
