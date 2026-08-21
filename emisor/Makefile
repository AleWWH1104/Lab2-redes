.PHONY: run test-hamming test-fletcher clean help

PYTHON ?= python3

run:
	cd src && $(PYTHON) main.py

test-hamming:
	cd src && $(PYTHON) hamming.py

test-fletcher:
	cd src && $(PYTHON) fletcher.py

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

help:
	@echo "make run            ejecuta el emisor en modo interactivo"
	@echo "make test-hamming   prueba local del codigo de Hamming"
	@echo "make test-fletcher  prueba local del checksum de Fletcher"
	@echo "make clean          borra los archivos temporales de Python"
