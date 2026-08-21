import Enlace.Enlace;

/** Capa de Aplicacion: muestra el resultado y arma la respuesta para el emisor. */
public class Aplicacion {

    public static void mostrarMensaje(String mensaje, Enlace.Resultado resultado) {
        System.out.println("  algoritmo: " + resultado.algoritmo);
        System.out.println("  bloque: " + resultado.bloque);

        if (resultado.huboErrorNoCorregible) {
            System.out.println("  estado: error no corregible");
            System.out.println("  detalle: " + resultado.detalle);
        } else {
            System.out.println("  estado: mensaje recuperado");
            System.out.println("  detalle: " + resultado.detalle);
            System.out.println("  mensaje: " + mensaje);
        }
        System.out.println();
    }

    /**
     * Una linea, campos separados por '|'. El mensaje va de ultimo porque puede
     * contener el separador.
     *
     *     OK|algoritmo|bloque|bitsCorregidos|mensaje
     *     ERROR|algoritmo|bloque|detalle
     */
    public static String construirRespuesta(String mensaje, Enlace.Resultado resultado) {
        if (resultado.huboErrorNoCorregible) {
            return "ERROR|" + resultado.algoritmo + "|" + resultado.bloque + "|"
                    + resultado.detalle;
        }
        return "OK|" + resultado.algoritmo + "|" + resultado.bloque + "|"
                + resultado.bitsCorregidos + "|" + mensaje;
    }
}
