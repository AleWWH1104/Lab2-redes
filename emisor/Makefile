.PHONY: run test clean

# Ejecutar el emisor
run:
	cd src && python3 main.py

# Test de Hamming
test:
	cd src && python3 hamming.py

# Limpiar
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

help:
	@echo "Comandos disponibles:"
	@echo "  make run    - Ejecutar el emisor"
	@echo "  make test   - Test de Hamming"
	@echo "  make clean  - Limpiar archivos temporales"
