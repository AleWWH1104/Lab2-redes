"""
Genera gráficas a partir de los resultados de pruebas.
"""

import csv
import matplotlib.pyplot as plt
import numpy as np

# Leer datos
csv_path = '/Users/anggiequezada/Desktop/UVG/Redes/lab2-redes/Lab2-redes/pruebas/resultados/pruebas.csv'

datos = []
with open(csv_path, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        datos.append({
            'mensaje': row['mensaje'],
            'tasa': float(row['tasa_error_teor']),
            'errores_intro': int(row['errores_introducidos']),
            'errores_corr': int(row['errores_corregidos']),
            'bits_perdidos': int(row['bits_perdidos']),
            'overhead': float(row['overhead_pct']),
            'correcto': row['correcto'] == 'True',
        })

# Agrupar por tasa de error
tasas = sorted(set(d['tasa'] for d in datos))
resultados_por_tasa = {tasa: [] for tasa in tasas}

for d in datos:
    resultados_por_tasa[d['tasa']].append(d)

# ============================================================================
# GRÁFICA 1: Tasa de éxito vs Tasa de error
# ============================================================================

fig, ax = plt.subplots(figsize=(10, 6))

tasas_list = []
exito_pct = []

for tasa in tasas:
    pruebas = resultados_por_tasa[tasa]
    correctas = sum(1 for p in pruebas if p['correcto'])
    pct = (correctas / len(pruebas)) * 100
    tasas_list.append(tasa * 100)  # Convertir a porcentaje
    exito_pct.append(pct)

ax.plot(tasas_list, exito_pct, marker='o', linewidth=2, markersize=8, color='#2E86AB')
ax.set_xlabel('Tasa de Error (%)', fontsize=12)
ax.set_ylabel('Tasa de Éxito (%)', fontsize=12)
ax.set_title('Hamming(7,4): Recuperación vs. Tasa de Error', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)
ax.set_ylim(-5, 105)

plt.tight_layout()
plt.savefig('/Users/anggiequezada/Desktop/UVG/Redes/lab2-redes/Lab2-redes/pruebas/graficas/tasa_exito.png', dpi=300)
print("✓ Gráfica 1: tasa_exito.png")

# ============================================================================
# GRÁFICA 2: Errores introducidos vs Errores corregidos
# ============================================================================

fig, ax = plt.subplots(figsize=(10, 6))

for tasa in tasas:
    pruebas = resultados_por_tasa[tasa]
    errores_intro = [p['errores_intro'] for p in pruebas]
    errores_corr = [p['errores_corr'] for p in pruebas]

    # Promedios
    intro_prom = np.mean(errores_intro)
    corr_prom = np.mean(errores_corr)

    # Gráficar
    ax.scatter([intro_prom], [corr_prom], s=150, label=f'{tasa*100:.0f}%', alpha=0.7)

ax.set_xlabel('Errores Introducidos', fontsize=12)
ax.set_ylabel('Errores Corregidos', fontsize=12)
ax.set_title('Eficacia de Hamming(7,4)', fontsize=14, fontweight='bold')
ax.legend(title='Tasa Error', loc='upper left')
ax.grid(True, alpha=0.3)

# Diagonal de referencia (corrección perfecta)
max_val = max(ax.get_xlim()[1], ax.get_ylim()[1])
ax.plot([0, max_val], [0, max_val], 'r--', alpha=0.5, label='Corrección perfecta')

plt.tight_layout()
plt.savefig('/Users/anggiequezada/Desktop/UVG/Redes/lab2-redes/Lab2-redes/pruebas/graficas/errores_corregidos.png', dpi=300)
print("✓ Gráfica 2: errores_corregidos.png")

# ============================================================================
# GRÁFICA 3: Overflow (Overhead)
# ============================================================================

fig, ax = plt.subplots(figsize=(10, 6))

# El overhead es constante (75% para Hamming 7,4)
overhead_prom = np.mean([d['overhead'] for d in datos])

ax.bar(['Hamming(7,4)'], [overhead_prom], color='#A23B72', alpha=0.7, width=0.5)
ax.set_ylabel('Overhead (%)', fontsize=12)
ax.set_title('Overhead de Codificación', fontsize=14, fontweight='bold')
ax.set_ylim(0, 100)

# Añadir etiqueta
ax.text(0, overhead_prom + 2, f'{overhead_prom:.1f}%', ha='center', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('/Users/anggiequezada/Desktop/UVG/Redes/lab2-redes/Lab2-redes/pruebas/graficas/overhead.png', dpi=300)
print("✓ Gráfica 3: overhead.png")

# ============================================================================
# GRÁFICA 4: Bits perdidos vs Tasa error
# ============================================================================

fig, ax = plt.subplots(figsize=(10, 6))

for mensaje in ['Hi', 'test', 'Hola Mundo']:
    datos_msg = [d for d in datos if d['mensaje'] == mensaje]
    tasas_msg = sorted(set(d['tasa'] for d in datos_msg))
    bits_perdidos = []

    for tasa in tasas_msg:
        pruebas = [d for d in datos_msg if d['tasa'] == tasa]
        prom = np.mean([p['bits_perdidos'] for p in pruebas])
        bits_perdidos.append(prom)

    ax.plot([t*100 for t in tasas_msg], bits_perdidos, marker='o', label=mensaje, linewidth=2)

ax.set_xlabel('Tasa de Error (%)', fontsize=12)
ax.set_ylabel('Bits Perdidos', fontsize=12)
ax.set_title('Degradación vs. Tasa de Error', fontsize=14, fontweight='bold')
ax.legend()
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('/Users/anggiequezada/Desktop/UVG/Redes/lab2-redes/Lab2-redes/pruebas/graficas/bits_perdidos.png', dpi=300)
print("✓ Gráfica 4: bits_perdidos.png")

print("\n✓ Todas las gráficas generadas en pruebas/graficas/")
