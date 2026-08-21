.PHONY: all build run clean help

BIN := bin

all: build

# javac sigue las dependencias solas gracias a -sourcepath
build:
	javac -encoding UTF-8 -d $(BIN) -sourcepath src src/Main.java

# El puerto sale del .env de la raiz; PUERTO=... lo sobrescribe
run: build
	java -cp $(BIN) Main $(PUERTO)

clean:
	rm -rf $(BIN)

help:
	@echo "make build            compila las clases en bin/"
	@echo "make run              levanta el receptor con el puerto del .env"
	@echo "make run PUERTO=5001  levanta el receptor ignorando el .env"
	@echo "make clean            borra bin/"
