package Enlace;

/** Codigo de Hamming (n, m) con (m + r + 1) <= 2^r, aplicado por bloques. */
public class Hamming {

    public static class Resultado {
        public final String bitsMensaje;
        public final int bitsCorregidos;
        public final int erroresDetectadosSinCorregir;

        Resultado(String bitsMensaje, int bitsCorregidos, int erroresDetectadosSinCorregir) {
            this.bitsMensaje = bitsMensaje;
            this.bitsCorregidos = bitsCorregidos;
            this.erroresDetectadosSinCorregir = erroresDetectadosSinCorregir;
        }
    }

    public static int calcularR(int m) {
        int r = 1;
        while (m + r + 1 > (1 << r)) {
            r++;
        }
        return r;
    }

    public static int bitsPorBloque(int m) {
        return m + calcularR(m);
    }

    public static int numeroDeBloques(int longitudMensaje, int m) {
        return (longitudMensaje + m - 1) / m;
    }

    /**
     * Recorre el payload bloque por bloque, corrige un bit por bloque cuando el
     * sindrome lo senala y devuelve los primeros longitudMensaje bits de datos
     * (el resto es el padding que agrego el emisor).
     */
    public static Resultado verificarYCorregir(String payload, int m, int longitudMensaje) {
        int r = calcularR(m);
        int n = m + r;
        int bloques = numeroDeBloques(longitudMensaje, m);

        if (payload.length() < bloques * n) {
            throw new IllegalArgumentException(
                    "Payload incompleto: se esperaban " + (bloques * n)
                            + " bits y llegaron " + payload.length());
        }

        StringBuilder datos = new StringBuilder();
        int corregidos = 0;
        int detectadosSinCorregir = 0;

        for (int b = 0; b < bloques; b++) {
            int[] bits = new int[n + 1]; // 1-indexado
            for (int i = 1; i <= n; i++) {
                bits[i] = payload.charAt(b * n + i - 1) - '0';
            }

            int sindrome = 0;
            for (int j = 0; j < r; j++) {
                int posParidad = 1 << j;
                int xor = 0;
                for (int pos = 1; pos <= n; pos++) {
                    if ((pos & posParidad) != 0) {
                        xor ^= bits[pos];
                    }
                }
                if (xor != 0) {
                    sindrome += posParidad;
                }
            }

            if (sindrome != 0) {
                if (sindrome <= n) {
                    bits[sindrome] ^= 1;
                    corregidos++;
                } else {
                    // Sindrome fuera de rango: hubo mas de un error en el bloque
                    detectadosSinCorregir++;
                }
            }

            for (int pos = 1; pos <= n; pos++) {
                if ((pos & (pos - 1)) != 0) {
                    datos.append(bits[pos]);
                }
            }
        }

        return new Resultado(datos.substring(0, longitudMensaje), corregidos, detectadosSinCorregir);
    }
}
