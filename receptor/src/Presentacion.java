/**
 * Capa de Presentacion: convierte los bits (ASCII de 8 bits por caracter)
 * de vuelta a texto legible.
 */
public class Presentacion {

    public static String decodificarMensaje(String bitsAscii) {
        StringBuilder mensaje = new StringBuilder();

        for (int i = 0; i + 8 <= bitsAscii.length(); i += 8) {
            String byteStr = bitsAscii.substring(i, i + 8);
            int valor = Integer.parseInt(byteStr, 2);
            mensaje.append((char) valor);
        }

        return mensaje.toString();
    }
}