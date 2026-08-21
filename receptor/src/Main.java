import Enlace.Enlace;

public class Main {

    // Puerto acordado con el emisor
    private static final int PUERTO = 5000;

    public static void main(String[] args) throws Exception {

        // 1. Capa Transmision: recibe la trama cruda (bits) por el socket
        Transmision transmision = new Transmision(PUERTO);
        String tramaBinaria = transmision.recibirInformacion();

        // 2. Capa Enlace: verifica integridad y corrige si el algoritmo lo permite
        Enlace.Resultado resultado = Enlace.verificarIntegridad(tramaBinaria);

        // 3. Capa Presentacion: si no hubo error, decodifica binario -> texto
        String mensajeFinal = null;
        if (!resultado.huboErrorNoCorregible) {
            mensajeFinal = Presentacion.decodificarMensaje(resultado.bitsMensaje);
        }

        // 4. Capa Aplicacion: muestra el mensaje o el error
        Aplicacion.mostrarMensaje(mensajeFinal, resultado.huboErrorNoCorregible);
    }
}