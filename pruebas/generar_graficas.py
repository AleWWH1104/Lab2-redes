"""
Genera las graficas del laboratorio 2 a partir de pruebas/resultados/pruebas.csv.

    python generar_graficas.py
"""

import argparse
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTRADA = os.path.join(RAIZ, "pruebas", "resultados", "pruebas.csv")
DESTINO = os.path.join(RAIZ, "pruebas", "graficas")

ORDEN = ["hamming 4", "hamming 8", "hamming 16", "hamming global",
         "fletcher 8", "fletcher 16", "fletcher 32"]

COLORES = {
    "hamming 4": "#1f4e79",
    "hamming 8": "#2e75b6",
    "hamming 16": "#7ba7d7",
    "hamming global": "#a9c4e4",
    "fletcher 8": "#843c0c",
    "fletcher 16": "#c55a11",
    "fletcher 32": "#e8a87c",
}

TASA_FIJA = 0.01  # 1/100, usada en la grafica por tamano de mensaje


def configuraciones_presentes(datos):
    return [c for c in ORDEN if c in set(datos["configuracion"])]


def grafica_exito_vs_error(datos, destino):
    fig, ax = plt.subplots(figsize=(9, 5.5))

    for nombre in configuraciones_presentes(datos):
        grupo = datos[datos["configuracion"] == nombre]
        serie = grupo.groupby("tasa_error")["entregado_correcto"].mean() * 100
        estilo = "--" if nombre.startswith("fletcher") else "-"
        ax.plot(serie.index * 100, serie.values, marker="o", markersize=5,
                linestyle=estilo, color=COLORES.get(nombre), label=nombre)

    ax.set_xlabel("Probabilidad de error por bit (%)")
    ax.set_ylabel("Mensajes entregados correctamente (%)")
    ax.set_title("Entrega correcta segun la probabilidad de error")
    ax.set_ylim(-5, 105)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, ncol=2)

    fig.tight_layout()
    ruta = os.path.join(destino, "exito_vs_error.png")
    fig.savefig(ruta, dpi=200)
    plt.close(fig)
    return ruta


def grafica_overhead(datos, destino):
    fig, ax = plt.subplots(figsize=(9, 5.5))

    for nombre in configuraciones_presentes(datos):
        grupo = datos[datos["configuracion"] == nombre]
        serie = grupo.groupby("bits_mensaje")["overhead_pct"].mean()
        estilo = "--" if nombre.startswith("fletcher") else "-"
        ax.plot(serie.index, serie.values, marker="o", markersize=5,
                linestyle=estilo, color=COLORES.get(nombre), label=nombre)

    ax.set_xlabel("Tamano del mensaje (bits)")
    ax.set_ylabel("Overhead (%)")
    ax.set_title("Bits de redundancia agregados segun el tamano del mensaje")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, ncol=2)

    fig.tight_layout()
    ruta = os.path.join(destino, "overhead.png")
    fig.savefig(ruta, dpi=200)
    plt.close(fig)
    return ruta


def grafica_exito_vs_tamano(datos, destino, tasa):
    disponibles = sorted(datos["tasa_error"].unique())
    tasa = min(disponibles, key=lambda t: abs(t - tasa))
    subconjunto = datos[datos["tasa_error"] == tasa]

    fig, ax = plt.subplots(figsize=(9, 5.5))

    for nombre in configuraciones_presentes(subconjunto):
        grupo = subconjunto[subconjunto["configuracion"] == nombre]
        serie = grupo.groupby("bits_mensaje")["entregado_correcto"].mean() * 100
        estilo = "--" if nombre.startswith("fletcher") else "-"
        ax.plot(serie.index, serie.values, marker="o", markersize=5,
                linestyle=estilo, color=COLORES.get(nombre), label=nombre)

    ax.set_xlabel("Tamano del mensaje (bits)")
    ax.set_ylabel("Mensajes entregados correctamente (%)")
    ax.set_title(f"Entrega correcta segun el tamano del mensaje "
                 f"(probabilidad de error {tasa:.4f})")
    ax.set_ylim(-5, 105)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, ncol=2)

    fig.tight_layout()
    ruta = os.path.join(destino, "exito_vs_tamano.png")
    fig.savefig(ruta, dpi=200)
    plt.close(fig)
    return ruta


def grafica_desenlaces(datos, destino):
    """Correcto / error detectado / fallo silencioso, por configuracion."""
    nombres = configuraciones_presentes(datos)

    correcto, detectado, silencioso = [], [], []
    for nombre in nombres:
        grupo = datos[datos["configuracion"] == nombre]
        n = len(grupo)
        ok = grupo["entregado_correcto"].sum()
        det = (grupo["detecto_error"] & ~grupo["entregado_correcto"]).sum()
        correcto.append(ok / n * 100)
        detectado.append(det / n * 100)
        silencioso.append((n - ok - det) / n * 100)

    fig, ax = plt.subplots(figsize=(9, 5.5))
    base = [0] * len(nombres)

    ax.bar(nombres, correcto, color="#2e7d32", label="entregado correcto")
    base = correcto
    ax.bar(nombres, detectado, bottom=base, color="#f9a825", label="error detectado")
    base = [a + b for a, b in zip(base, detectado)]
    ax.bar(nombres, silencioso, bottom=base, color="#c62828", label="fallo silencioso")

    ax.set_ylabel("Porcentaje de envios (%)")
    ax.set_title("Desenlace de los envios, agregando todas las tasas de error")
    ax.set_ylim(0, 100)
    ax.tick_params(axis="x", rotation=20)
    ax.legend(fontsize=9)

    fig.tight_layout()
    ruta = os.path.join(destino, "desenlaces.png")
    fig.savefig(ruta, dpi=200)
    plt.close(fig)
    return ruta


def main():
    parser = argparse.ArgumentParser(description="Graficas del laboratorio 2")
    parser.add_argument("--entrada", default=ENTRADA)
    parser.add_argument("--destino", default=DESTINO)
    parser.add_argument("--tasa", type=float, default=TASA_FIJA)
    args = parser.parse_args()

    if not os.path.isfile(args.entrada):
        print(f"No existe {args.entrada}")
        print("Corre primero:  python test_automatico.py")
        sys.exit(1)

    datos = pd.read_csv(args.entrada)
    for columna in ("entregado_correcto", "detecto_error"):
        datos[columna] = datos[columna].astype(str).str.lower() == "true"

    os.makedirs(args.destino, exist_ok=True)

    rutas = [
        grafica_exito_vs_error(datos, args.destino),
        grafica_overhead(datos, args.destino),
        grafica_exito_vs_tamano(datos, args.destino, args.tasa),
        grafica_desenlaces(datos, args.destino),
    ]

    for ruta in rutas:
        print(os.path.relpath(ruta, RAIZ))


if __name__ == "__main__":
    main()
