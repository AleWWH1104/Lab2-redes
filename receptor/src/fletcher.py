"""
Fletcher's Checksum - Detección de errores

ESTRUCTURA:

1. calcular_fletcher(binario, block_size=8):
   - Procesar mensaje de block_size en block_size bits
   - Para cada bloque: suma1 = (suma1 + valor) % modulo
   - Para cada bloque: suma2 = (suma2 + suma1) % modulo
   - Retornar (suma1, suma2)

2. verificar_fletcher(binario, suma1_esperada, suma2_esperada, block_size=8):
   - Calcular suma1 y suma2 nuevamente
   - Retornar True si coinciden con lo esperado

VARIABLES:
- modulo = 2^block_size - 1 (ej: 255 si block_size=8)
- block_size: 8, 16 o 32 bits (usar mismo que emisor)

PROPÓSITO:
Detectar si el mensaje tiene errores irrecuperables después de Hamming.
Si Fletcher falla, el mensaje fue corrupto y no se puede confiar en él.
"""

print("TODO: Implementar Fletcher en tu lenguaje elegido")
print("Ver comentarios arriba para la estructura")
