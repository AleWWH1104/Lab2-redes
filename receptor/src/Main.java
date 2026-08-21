import Enlace.Enlace;
import java.io.IOException;

public class Main {

    public static void main(String[] args) {
        // El argumento de linea de comandos gana sobre el .env
        int puerto = Config.getInt("PUERTO", 5000);
        if (args.length > 0) {
            try {
                puerto = Integer.parseInt(args[0]);
            } catch (NumberFormatException e) {
                System.err.println("Puerto invalido: " + args[0]);
                System.exit(1);
            }
        }

        try (Transmision transmision = new Transmision(puerto)) {
            System.out.println("Receptor escuchando en el puerto " + transmision.getPuerto());
            System.out.println("Ctrl+C para detener.");
            System.out.println();

            while (true) {
                atenderConexion(transmision);
            }
        } catch (IOException e) {
            System.err.println("No se pudo abrir el puerto " + puerto + ": " + e.getMessage());
            System.exit(1);
        }
    }

    private static void atenderConexion(Transmision transmision) {
        try (Transmision.Conexion conexion = transmision.esperarConexion()) {
            String tramaBinaria = conexion.recibirInformacion();

            if (tramaBinaria == null || tramaBinaria.isEmpty()) {
                System.out.println("Conexion desde " + conexion.getOrigen() + " sin datos.");
                System.out.println();
                return;
            }

            System.out.println("Trama desde " + conexion.getOrigen()
                    + " (" + tramaBinaria.length() + " bits)");

            Enlace.Resultado resultado = Enlace.verificarIntegridad(tramaBinaria);

            String mensaje = null;
            if (!resultado.huboErrorNoCorregible) {
                mensaje = Presentacion.decodificarMensaje(resultado.bitsMensaje);
            }

            Aplicacion.mostrarMensaje(mensaje, resultado);
            conexion.enviarRespuesta(Aplicacion.construirRespuesta(mensaje, resultado));

        } catch (IOException e) {
            System.err.println("Fallo de socket: " + e.getMessage());
            System.err.println();
        } catch (RuntimeException e) {
            // Una trama mal formada no debe tumbar el receptor
            System.err.println("Trama descartada: " + e);
            System.err.println();
        }
    }
}
