import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.net.ServerSocket;
import java.net.Socket;

/* Capa de Transmision: expone un puerto y espera la trama del emisor.*/
public class Transmision {

    private final int puerto;

    public Transmision(int puerto) {
        this.puerto = puerto;
    }

    public String recibirInformacion() throws IOException {
        try (ServerSocket serverSocket = new ServerSocket(puerto)) {
            System.out.println("[Receptor] Escuchando en el puerto " + puerto + " ...");

            try (Socket cliente = serverSocket.accept();
                    BufferedReader in = new BufferedReader(
                            new InputStreamReader(cliente.getInputStream()))) {

                System.out.println("[Receptor] Conexion recibida de " + cliente.getInetAddress());
                String trama = in.readLine();
                System.out.println("[Receptor] Trama recibida (" + trama.length() + " bits)");
                return trama;
            }
        }
    }
}