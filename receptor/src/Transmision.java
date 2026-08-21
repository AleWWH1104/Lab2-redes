import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.PrintWriter;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;

/**
 * Capa de Transmision. Abre el puerto una sola vez y queda escuchando; cada
 * conexion entrante se entrega como una Conexion que permite leer la trama y
 * responderle al emisor.
 */
public class Transmision implements AutoCloseable {

    private final ServerSocket serverSocket;

    public Transmision(int puerto) throws IOException {
        serverSocket = new ServerSocket();
        serverSocket.setReuseAddress(true);
        serverSocket.bind(new InetSocketAddress(puerto));
    }

    public int getPuerto() {
        return serverSocket.getLocalPort();
    }

    public Conexion esperarConexion() throws IOException {
        return new Conexion(serverSocket.accept());
    }

    @Override
    public void close() throws IOException {
        serverSocket.close();
    }

    public static class Conexion implements AutoCloseable {

        private final Socket socket;
        private final BufferedReader entrada;
        private final PrintWriter salida;

        Conexion(Socket socket) throws IOException {
            this.socket = socket;
            this.entrada = new BufferedReader(
                    new InputStreamReader(socket.getInputStream(), StandardCharsets.UTF_8));
            this.salida = new PrintWriter(
                    new java.io.OutputStreamWriter(socket.getOutputStream(),
                            StandardCharsets.UTF_8), true);
        }

        public String getOrigen() {
            return socket.getInetAddress().getHostAddress();
        }

        /** Una trama por linea. Devuelve null si el emisor cerro sin enviar nada. */
        public String recibirInformacion() throws IOException {
            String linea = entrada.readLine();
            return linea == null ? null : linea.trim();
        }

        public void enviarRespuesta(String respuesta) {
            salida.println(respuesta);
            salida.flush();
        }

        @Override
        public void close() throws IOException {
            socket.close();
        }
    }
}
