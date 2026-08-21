# Laboratorio 2 - Detección y corrección de errores

CC3067 Redes, Universidad del Valle de Guatemala, Ciclo 2 de 2026.

Dos aplicaciones que se comunican por sockets TCP a través de un canal con ruido
simulado. El emisor está en **Python** y el receptor en **Java**

| Algoritmo                   | Tipo       | Dónde                                        |
| --------------------------- | ---------- | -------------------------------------------- |
| Hamming `(m + r + 1) ≤ 2^r` | Corrección | Emisor codifica, receptor verifica y corrige |
| Fletcher checksum           | Detección  | Emisor calcula, receptor verifica            |

---

## Requisitos

- Python 3.8 o superior (el emisor no usa dependencias externas)
- JDK 8 o superior (probado con OpenJDK 21)
- Solo para las gráficas: `matplotlib` y `pandas`

---

## Estructura

```
Lab2-redes/
├── .env                        host y puerto compartidos por ambas apps
├── emisor/                     aplicación emisora (Python)
│   ├── Makefile
│   ├── requirements.txt
│   └── src/
│       ├── main.py             capas aplicación, ruido y transmisión
│       ├── trama.py            formato de trama y capa de enlace
│       ├── hamming.py          código de Hamming genérico
│       ├── fletcher.py         checksum de Fletcher
│       └── config.py           lectura del .env
├── receptor/                   aplicación receptora (Java)
│   ├── Makefile
│   └── src/
│       ├── Main.java           orquesta el flujo, escucha en bucle
│       ├── Transmision.java    capa de transmisión (socket servidor)
│       ├── Presentacion.java   capa de presentación (binario a texto)
│       ├── Aplicacion.java     capa de aplicación (muestra y responde)
│       ├── Config.java         lectura del .env
│       └── Enlace/
│           ├── Enlace.java     capa de enlace, lee el header y despacha
│           ├── Hamming.java    verificación y corrección
│           └── Fletcher.java   verificación del checksum
└── pruebas/
    ├── test_automatico.py      corrida masiva por socket, genera el CSV
    ├── generar_graficas.py     gráficas a partir del CSV
    ├── resultados/             pruebas.csv y el reporte
    └── graficas/               PNG generados
```

---

## Configuración

El host y el puerto viven en un solo lugar, el archivo `.env` de la raíz. Las dos
aplicaciones lo leen, así que cambiarlo ahí basta para cambiar ambas.

```
HOST=127.0.0.1
PUERTO=5000
```

`HOST` es la dirección de la máquina donde corre el **receptor**. Si prueban en la
misma computadora se queda en `127.0.0.1`; si usan dos máquinas, va la IP real de
la del receptor. El receptor ignora ese campo (escucha en todas sus interfaces),
solo el emisor lo usa para conectarse.

---

## Cómo ejecutar

El receptor va primero, siempre. Necesitás dos terminales.

### Terminal 1: receptor

```bash
cd receptor
javac -encoding UTF-8 -d bin -sourcepath src src/Main.java
java -cp bin Main
```

Queda escuchando y **no se cierra entre mensajes**: podés mandarle tramas todas las
veces que quieras sin reiniciarlo. `Ctrl+C` para detenerlo.

Solo hay que recompilar cuando se modifica un archivo `.java`.

Opciones:

```bash
java -cp bin Main 5001        # ignora el puerto del .env
java -cp bin Main -s          # modo silencioso, para la corrida de pruebas
```

### Terminal 2: emisor

```bash
cd emisor/src
python main.py
```

Pregunta cuatro cosas:

| Pregunta      | Qué es                                                                              |
| ------------- | ----------------------------------------------------------------------------------- |
| Mensaje       | El texto a enviar                                                                   |
| Algoritmo     | `hamming` o `fletcher`                                                              |
| Bloque        | Hamming: `4`, `8`, `16`, o `0` para el mensaje completo. Fletcher: `8`, `16` o `32` |
| Tasa de error | Probabilidad de que cada bit se voltee: `1/100`, `0.01` o `0`                       |

También acepta todo por flags, sin preguntar nada:

```bash
python main.py --mensaje "Hola" --algoritmo hamming --bloque 8 --tasa 1/100
```

Flags disponibles: `--mensaje`, `--algoritmo`, `--bloque`, `--tasa`, `--host`,
`--puerto`, `--semilla`. Lo que no se pase, se pregunta. `--semilla` fija el ruido
para poder repetir una corrida idéntica.

### Con Makefile

Ambas carpetas tienen `Makefile` (`make run`, `make build`, `make clean`). En
Windows `make` no viene instalado, así que ahí conviene usar los comandos directos
de arriba.

---

## Formato de trama

Lo más importante del acuerdo entre las dos aplicaciones. Todo son caracteres
`'0'` y `'1'`, terminados en salto de línea:

```
[2 bits ALGORITMO][2 bits BLOQUE][16 bits LONGITUD][PAYLOAD]
```

| Campo     | Valores                                                                                                          |
| --------- | ---------------------------------------------------------------------------------------------------------------- |
| ALGORITMO | `00` Hamming, `01` Fletcher                                                                                      |
| BLOQUE    | Hamming: `00`=4, `01`=8, `10`=16, `11`=mensaje completo. Fletcher: `00`=8, `01`=16, `10`=32                      |
| LONGITUD  | Bits del mensaje ASCII original, sin padding ni redundancia                                                      |
| PAYLOAD   | Hamming: codewords de `n = m + r` bits concatenados. Fletcher: datos con padding + checksum de `2 × bloque` bits |

El ruido se aplica **solo al PAYLOAD**. El header es metadata que la capa de
transmisión necesita para saber cómo leer la trama; si se corrompiera, el receptor
no sabría ni qué algoritmo aplicar y las pruebas dejarían de medir el algoritmo.

El receptor contesta una línea:

```
OK|algoritmo|bloque|bitsCorregidos|mensaje
ERROR|algoritmo|bloque|detalle
```

El mensaje va al final porque puede contener el separador `|`.

---

## Pruebas

Levantá el receptor en modo silencioso y corré la suite:

```bash
# Terminal 1
cd receptor && java -cp bin Main -s

# Terminal 2
cd pruebas
python test_automatico.py
```

Para las gráficas:

```bash
pip install matplotlib pandas
python generar_graficas.py
```

Genera cuatro PNG en `pruebas/graficas/`:

| Archivo               | Qué muestra                                                    |
| --------------------- | -------------------------------------------------------------- |
| `exito_vs_error.png`  | Entrega correcta según la probabilidad de error                |
| `overhead.png`        | Bits de redundancia según el tamaño del mensaje                |
| `exito_vs_tamano.png` | Entrega correcta según el tamaño del mensaje                   |
| `desenlaces.png`      | Correcto, error detectado y fallo silencioso por configuración |

Cada envío se clasifica en tres desenlaces:

- **entregado correcto**: el texto llegó igual al original
- **error detectado**: el receptor avisó que la trama venía rota
- **fallo silencioso**: el receptor reportó éxito pero entregó un texto distinto

Esa tercera categoría es la que separa a los dos algoritmos: Hamming corrige mal
cuando hay dos o más errores en un bloque y no se da cuenta, mientras que Fletcher
nunca entrega un dato malo haciéndolo pasar por bueno.

---
