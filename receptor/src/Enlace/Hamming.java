package Enlace;

/* Codigo de Hamming -> m + r + 1 <= 2^r */
public class Hamming {

    /** Calcula el minimo r que cumple (m + r + 1) <= 2^r */
    public static int calcularR(int m) {
        int r = 1;
        while (m + r + 1 > (1 << r)) {
            r++;
        }
        return r;
    }

    /**
     * Verifica el codeword recibido, corrige 1 bit si detecta error,
     * y devuelve solo los bits de datos (sin los bits de paridad).
     */
    public static String verificarYCorregir(String codewordStr, int m) {
        int n = codewordStr.length();
        int[] bits = new int[n + 1]; // 1-indexado; bits[0] no se usa
        for (int i = 1; i <= n; i++) {
            bits[i] = codewordStr.charAt(i - 1) - '0';
        }

        int r = calcularR(m);
        int sindrome = 0;

        for (int j = 0; j < r; j++) {
            int posParidad = 1 << j; // 1, 2, 4, 8, ...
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

        // Si el sindrome no es 0, hay un bit erroneo en esa posicion -> se invierte
        if (sindrome != 0 && sindrome <= n) {
            bits[sindrome] ^= 1;
        }

        // Extraer solo los bits de datos (posiciones que NO son potencia de 2)
        StringBuilder data = new StringBuilder();
        for (int pos = 1; pos <= n; pos++) {
            boolean esPotenciaDeDos = (pos & (pos - 1)) == 0;
            if (!esPotenciaDeDos) {
                data.append(bits[pos]);
            }
        }

        return data.toString();
    }
}