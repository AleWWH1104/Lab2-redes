"""
RECEPTOR - Servidor de socket TCP
Laboratorio 2: Recibe trama codificada con Hamming, decodifica y corrige errores.

ESTRUCTURA (implementar en tu lenguaje):

1. CAPA TRANSMISIÓN
   - Crear socket servidor en 127.0.0.1:5000
   - Escuchar conexiones entrantes
   - Recibir trama (string de bits + metadata)

2. CAPA ENLACE
   - Parsear trama:
     [LONG_MSG (16 bits)] + [HAMMING_BITS] + ["|" + TASA_ERROR]
   - Decodificar Hamming(7,4): procesar de 7 en 7 bits
     - Recalcular síndrome (paridades)
     - Si síndrome != 0, corregir el bit en esa posición
     - Extraer 4 bits de datos de cada bloque
   - Aplicar Fletcher para detección (complemento)

3. CAPA PRESENTACIÓN
   - Convertir binario a texto (8 bits por carácter, ASCII)

4. CAPA APLICACIÓN
   - Mostrar mensaje recuperado
   - Reportar: errores corregidos, tasa de error

EJEMPLO DE FLUJO:
   Recibir: "0000000101000001001100011110011..." (485 chars)
   ↓
   Parsear: long=264 bits, hamming=462 bits, tasa=0.0
   ↓
   Decodificar Hamming: recuperar 264 bits originales
   ↓
   Convertir a texto: "largo mensaje con muchas palabras"
   ↓
   Responder: "✓ RECIBIDO\nMensaje: 'largo...'"

ALGORITMOS A IMPLEMENTAR:

1. Hamming(7,4) Decodificación:
   - Entrada: 7 bits (posiblemente con 1 error)
   - Calcular: p1 = XOR(bits en posiciones 1,3,5,7)
   - Calcular: p2 = XOR(bits en posiciones 2,3,6,7)
   - Calcular: p3 = XOR(bits en posiciones 4,5,6,7)
   - Síndrome = p1*1 + p2*2 + p3*4
   - Si síndrome != 0: invertir bit en posición 'síndrome'
   - Extraer bits de datos (posiciones 3,5,6,7)

2. Fletcher Checksum (opcional, para detección adicional):
   - Procesar mensaje en bloques (8, 16 o 32 bits)
   - Acumular suma1 = (suma1 + bloque) % modulo
   - Acumular suma2 = (suma2 + suma1) % modulo
   - Comparar checksums recibidos vs. calculados

NOTAS:
- Posiciones de Hamming son 1-indexed en la teoría, 0-indexed en código
- Si hay 2+ errores en un bloque, Hamming NO puede recuperar
- Fletcher detecta si el mensaje se corrompió irrecuperablemente
- El receptor DEBE responder algo por socket (confirmación)
"""

print("TODO: Implementar en tu lenguaje elegido")
print("Ver comentarios arriba para la estructura detallada")
