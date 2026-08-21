/**
 * Capa de Aplicacion: presenta el resultado final al usuario.
 */
public class Aplicacion {

    public static void mostrarMensaje(String mensaje, boolean huboErrorNoCorregible) {
        System.out.println();
        if (huboErrorNoCorregible) {
            System.out.println("\nERROR: se detectaron errores en la trama y no fue posible corregirlos.");
        } else {
            System.out.println("\nMensaje recibido correctamente:");
            System.out.println(" \"" + mensaje + "\"");
        }
    }
}