/** Capa de Presentacion: ASCII binario de 8 bits por caracter -> texto. */
public class Presentacion {

    public static String decodificarMensaje(String bitsAscii) {
        if (bitsAscii == null) {
            return null;
        }

        StringBuilder mensaje = new StringBuilder();
        for (int i = 0; i + 8 <= bitsAscii.length(); i += 8) {
            int valor = Integer.parseInt(bitsAscii.substring(i, i + 8), 2);
            mensaje.append((char) valor);
        }
        return mensaje.toString();
    }
}
