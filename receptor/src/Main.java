import Enlace.Enlace;
import java.io.IOException;

public class Main {

    public static void main(String[] args) {
        // El argumento de linea de comandos gana sobre el .env
        int puerto = Config.getInt("PUERTO", 5000);
        boolean silencioso = false;

        for (String arg : args) {
            if (arg.equals("-s") || arg.equals("--silencioso")) {
                silencioso = true;
                continue;
            }
            try {
                puerto = Integer.parseInt(arg);
            } catch (NumberFormatException e) {
                System.err.println("Argumento invalido: " + arg);
                System.err.println("Uso: java -cp bin Main [puerto] [-s|--silencioso]");
                System.exit(1);
            }
        }

        try (Transmision transmision = new Transmision(puerto)) {
            System.out.println("Receptor escuchando en el puerto " + transmision.getPuerto());
            if (silencioso) {
                System.out.println("Modo silencioso: solo se reporta el total atendido.");
            }
            System.out.println("Ctrl+C para detener.");
            System.out.println();

            long atendidas = 0;
            while (true) {
                atenderConexion(transmision, silencioso);
                atendidas++;
                if (silencioso && atendidas % 500 == 0) {
                    System.out.println("tramas atendidas: " + atendidas);
                }
            }
        } catch (IOException e) {
            System.err.println("No se pudo abrir el puerto " + puerto + ": " + e.getMessage());
            System.exit(1);
        }
    }

    private static void atenderConexion(Transmision transmision, boolean silencioso) {
        try (Transmision.Conexion conexion = transmision.esperarConexion()) {
            String tramaBinaria = conexion.recibirInformacion();

            if (tramaBinaria == null || tramaBinaria.isEmpty()) {
                if (!silencioso) {
                    System.out.println("Conexion desde " + conexion.getOrigen() + " sin datos.");
                    System.out.println();
                }
                return;
            }

            if (!silencioso) {
                System.out.println("Trama desde " + conexion.getOrigen()
                        + " (" + tramaBinaria.length() + " bits)");
            }

            Enlace.Resultado resultado = Enlace.verificarIntegridad(tramaBinaria);

            String mensaje = null;
            if (!resultado.huboErrorNoCorregible) {
                mensaje = Presentacion.decodificarMensaje(resultado.bitsMensaje);
            }

            if (!silencioso) {
                Aplicacion.mostrarMensaje(mensaje, resultado);
            }
            conexion.enviarRespuesta(Aplicacion.construirRespuesta(mensaje, resultado));

        } catch (IOException e) {
            System.err.println("Fallo de socket: " + e.getMessage());
        } catch (RuntimeException e) {
            // Una trama mal formada no debe tumbar el receptor
            System.err.println("Trama descartada: " + e);
        }
    }
}
