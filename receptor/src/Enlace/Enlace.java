package Enlace;

/**
 * Capa de Enlace: recibe la trama cruda (String de '0'/'1') y decide,
 * segun el header, si debe verificar/corregir con Hamming o con Fletcher.
 *
 * Formato de trama acordado:
 * [2 bits algoritmo] "00"=Hamming "01"=Fletcher
 * [16 bits longitud del mensaje original, en bits]
 * (si Fletcher) [2 bits tamano de bloque] "00"=8 "01"=16 "10"=32
 * [payload: codeword Hamming | datos+checksum Fletcher]
 */
public class Enlace {

    // Resultado que se pasa hacia la capa de Presentacion/Aplicacion
    public static class Resultado {
        public String bitsMensaje; // bits del mensaje ya limpios (sin redundancia)
        public boolean huboErrorNoCorregible;

        public Resultado(String bitsMensaje, boolean huboErrorNoCorregible) {
            this.bitsMensaje = bitsMensaje;
            this.huboErrorNoCorregible = huboErrorNoCorregible;
        }
    }

    public static Resultado verificarIntegridad(String trama) {
        String algoritmo = trama.substring(0, 2);
        int m = Integer.parseInt(trama.substring(2, 18), 2); // longitud mensaje original (bits)

        if (algoritmo.equals("00")) {
            // HAMMING (correccion)
            int r = Hamming.calcularR(m);
            int n = m + r;
            String codeword = trama.substring(18, 18 + n);

            String dataBits = Hamming.verificarYCorregir(codeword, m);
            // Hamming (SEC) siempre intenta corregir 1 bit -> nunca queda "no corregible"
            return new Resultado(dataBits, false);

        } else if (algoritmo.equals("01")) {
            // FLETCHER (deteccion)
            int blockSize = mapBlockSize(trama.substring(18, 20));
            int inicioDatos = 20;

            int paddedLen = ((m + blockSize - 1) / blockSize) * blockSize; // mensaje con padding
            String dataBits = trama.substring(inicioDatos, inicioDatos + paddedLen);
            String checksumBits = trama.substring(inicioDatos + paddedLen,
                    inicioDatos + paddedLen + 2 * blockSize);

            boolean valido = Fletcher.verificar(dataBits, checksumBits, blockSize);

            if (valido) {
                // quitar el padding, dejar solo los m bits reales del mensaje
                return new Resultado(dataBits.substring(0, m), false);
            } else {
                return new Resultado(null, true); // detectado, no corregible
            }

        } else {
            throw new IllegalArgumentException("Algoritmo desconocido en la trama: " + algoritmo);
        }
    }

    private static int mapBlockSize(String codigo) {
        switch (codigo) {
            case "00":
                return 8;
            case "01":
                return 16;
            case "10":
                return 32;
            default:
                throw new IllegalArgumentException("Tamano de bloque invalido: " + codigo);
        }
    }
}