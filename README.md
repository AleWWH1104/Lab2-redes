# Laboratorio 2 - Redes: Detección y Corrección de Errores

**Algoritmos:** Hamming(7,4) para corrección + Fletcher para detección  
**Lenguaje:** Python 3.8+  
**Protocolo:** TCP/IP en `127.0.0.1:5000`

---

## Estructura del Proyecto

```
lab2-redes/
├── README.md                     ← Este archivo
├── emisor/
│   ├── src/
│   │   ├── main.py              ← Programa principal (cliente)
│   │   ├── hamming.py           ← Codificación Hamming(7,4)
│   │   └── __init__.py          ← Vacío (marca como paquete)
│   ├── Makefile
│   └── requirements.txt
├── receptor/
│   ├── src/
│   │   ├── main.py              ← Programa principal (servidor) [TODO]
│   │   ├── fletcher.py          ← Implementar: Fletcher para detección
│   │   └── __init__.py
│   ├── Makefile
│   └── requirements.txt
├── docs/
│   └── Laboratorio2_Reporte.pdf
└── pruebas/
    ├── resultados/              ← CSVs de pruebas
    └── graficas/                ← Gráficas generadas
```

---

## Acuerdos Técnicos

| Punto | Valor |
|-------|-------|
| **IP** | `127.0.0.1` |
| **Puerto** | `5000` |
| **Protocolo** | TCP |
| **Emisor** | Python + Hamming(7,4) |
| **Receptor** | Python + Fletcher |
| **Encoding** | ASCII 8 bits/carácter |
| **Bloque Hamming** | 4 bits datos → 7 bits codificados |

---

## Formato de Trama

```
[LONG_MSG (16 bits)] + [HAMMING_BITS] + ["|" + TASA_ERROR]
```

**Ejemplo:**
- Mensaje: `"Hola"` (4 caracteres × 8 bits = 32 bits)
- Hamming (32 ÷ 4 = 8 bloques × 7 bits = 56 bits)
- Trama: `0000000000100000` (16 bits = 32 en decimal) + `[56 bits]` + `|0.0100`

---

## Cómo Ejecutar

### Opción 1: Usando Makefile

**Terminal 1 (Receptor):**
```bash
cd receptor
make run
# Queda esperando conexión en 127.0.0.1:5000
```

**Terminal 2 (Emisor):**
```bash
cd emisor
make run
# Pide: mensaje, tasa de error
# Envía la trama y muestra respuesta
```

### Opción 2: Directo con Python

**Terminal 1:**
```bash
cd receptor/src
python3 main.py
```

**Terminal 2:**
```bash
cd emisor/src
python3 main.py
```

---

## Tests

**Test de Hamming (verifica que codifica/decodifica bien):**
```bash
cd emisor/src
python3 hamming.py
```

**Test de Fletcher (cuando esté hecho):**
```bash
cd receptor/src
python3 fletcher.py
```

---

## Division de Trabajo

- **Emisor (vos):** ✅ Hecho
  - Capa Aplicación: pedir mensaje + tasa error
  - Capa Presentación: texto ↔ binario
  - Capa Enlace: Hamming(7,4)
  - Capa Ruido: introducir errores
  - Capa Transmisión: socket cliente

- **Receptor (tu compañera):** TODO
  - Capa Transmisión: socket servidor
  - Capa Enlace: decodificar Hamming + Fletcher
  - Capa Presentación: binario → texto
  - Capa Aplicación: mostrar resultado

---

## Notas Importantes

1. **Orden de ejecución:** Receptor PRIMERO (queda escuchando), luego Emisor
2. **Cambio de puerto:** Si `5000` está en uso, cambiar en ambos archivos main.py
3. **Encoding:** Asegurarse que ambos usen UTF-8 / ASCII correctamente
4. **Hamming:** Cada bloque de 4 bits → 7 bits codificados (overhead ~75%)

---

## Debugging

**Si dice "Connection refused":**
- El receptor no está corriendo
- Puerto 5000 ya está en uso (cambiar en ambos main.py)

**Si el mensaje no se recupera:**
- Error en la decodificación Hamming (revisar fletcher.py)
- Tasa de error muy alta (>1 error/bloque)

---

## Pruebas Recomendadas

1. **Sin error** (0/1): verifica que la comunicación funciona
2. **Error bajo** (1/1000): Hamming debe corregir
3. **Error medio** (1/100): Fletcher debe detectar si es incorregible
4. **Error alto** (1/10): ambos algoritmos detectan degradación

---

## Referencias

- Hamming(7,4): [Wikipedia](https://en.wikipedia.org/wiki/Hamming(7,4))
- Fletcher's checksum: [Wikipedia](https://en.wikipedia.org/wiki/Fletcher%27s_checksum)
- TCP/IP sockets Python: [docs.python.org](https://docs.python.org/3/library/socket.html)