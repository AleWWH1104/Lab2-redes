package Enlace;

/** Fletcher checksum con bloques de 8, 16 o 32 bits. Solo detecta errores. */
public class Fletcher {

    /** Suma acumulada y suma de sumas, modulo 2^blockSize - 1. */
    private static long[] calcularSumas(String dataBits, int blockSize) {
        long mod = (1L << blockSize) - 1;
        int numBloques = dataBits.length() / blockSize;

        long sum1 = 0;
        long sum2 = 0;
        for (int k = 0; k < numBloques; k++) {
            long bloque = Long.parseLong(dataBits.substring(k * blockSize, (k + 1) * blockSize), 2);
            sum1 = (sum1 + bloque) % mod;
            sum2 = (sum2 + sum1) % mod;
        }
        return new long[] { sum1, sum2 };
    }

    /** checksumBits mide 2*blockSize: sum1 seguido de sum2. */
    public static boolean verificar(String dataBits, String checksumBits, int blockSize) {
        long[] sums = calcularSumas(dataBits, blockSize);
        long recvSum1 = Long.parseLong(checksumBits.substring(0, blockSize), 2);
        long recvSum2 = Long.parseLong(checksumBits.substring(blockSize, 2 * blockSize), 2);
        return sums[0] == recvSum1 && sums[1] == recvSum2;
    }
}
