package Enlace;

/**
 * Fletcher checksum generico, con tamano de bloque configurable (8, 16 o 32).
 * Solo detecta errores, no los corrige.
 */
public class Fletcher {

    /** Recalcula sum1 y sum2 sobre los datos recibidos. */
    private static long[] calcularSumas(String dataBits, int blockSize) {
        long mod = (1L << blockSize) - 1;
        int numBloques = dataBits.length() / blockSize;

        long sum1 = 0, sum2 = 0;
        for (int k = 0; k < numBloques; k++) {
            String bloqueStr = dataBits.substring(k * blockSize, (k + 1) * blockSize);
            long bloqueVal = Long.parseLong(bloqueStr, 2);
            sum1 = (sum1 + bloqueVal) % mod;
            sum2 = (sum2 + sum1) % mod;
        }
        return new long[] { sum1, sum2 };
    }

    /**
     * Compara el checksum recalculado contra el recibido.
     * checksumBits debe medir 2*blockSize (sum1 seguido de sum2).
     */
    public static boolean verificar(String dataBits, String checksumBits, int blockSize) {
        long[] sums = calcularSumas(dataBits, blockSize);

        long recvSum1 = Long.parseLong(checksumBits.substring(0, blockSize), 2);
        long recvSum2 = Long.parseLong(checksumBits.substring(blockSize, 2 * blockSize), 2);

        return sums[0] == recvSum1 && sums[1] == recvSum2;
    }
}