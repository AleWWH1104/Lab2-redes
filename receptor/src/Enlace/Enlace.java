package Enlace;

/**
 * Capa de Enlace. Lee el header de la trama y decide si verifica con Hamming
 * o con Fletcher.
 *
 * Formato acordado con el emisor:
 *
 *     [2 bits ALGORITMO][2 bits BLOQUE][16 bits LONGITUD][PAYLOAD]
 *
 * ALGORITMO  00 = Hamming, 01 = Fletcher
 * BLOQUE     Hamming:  00 = 4, 01 = 8, 10 = 16, 11 = mensaje completo
 *            Fletcher: 00 = 8, 01 = 16, 10 = 32
 * LONGITUD   bits del mensaje ASCII original, sin padding ni redundancia
 */
public class Enlace {

    public static final int HEADER_BITS = 20;
    private static final int LONGITUD_BITS = 16;

    public static class Resultado {
        public String bitsMensaje;
        public boolean huboErrorNoCorregible;
        public String algoritmo = "desconocido";
        public String bloque = "-";
        public int bitsCorregidos;
        public String detalle = "";

        static Resultado exito(String bitsMensaje, String algoritmo, String bloque,
                int bitsCorregidos, String detalle) {
            Resultado r = new Resultado();
            r.bitsMensaje = bitsMensaje;
            r.huboErrorNoCorregible = false;
            r.algoritmo = algoritmo;
            r.bloque = bloque;
            r.bitsCorregidos = bitsCorregidos;
            r.detalle = detalle;
            return r;
        }

        static Resultado error(String algoritmo, String bloque, String detalle) {
            Resultado r = new Resultado();
            r.huboErrorNoCorregible = true;
            r.algoritmo = algoritmo;
            r.bloque = bloque;
            r.detalle = detalle;
            return r;
        }
    }

    public static Resultado verificarIntegridad(String trama) {
        if (trama == null || trama.isEmpty()) {
            return Resultado.error("desconocido", "-", "trama vacia");
        }
        if (trama.length() < HEADER_BITS) {
            return Resultado.error("desconocido", "-",
                    "trama demasiado corta: " + trama.length() + " bits");
        }
        for (int i = 0; i < trama.length(); i++) {
            char c = trama.charAt(i);
            if (c != '0' && c != '1') {
                return Resultado.error("desconocido", "-",
                        "la trama contiene un caracter que no es bit en la posicion " + i);
            }
        }

        String codigoAlgoritmo = trama.substring(0, 2);
        String codigoBloque = trama.substring(2, 4);
        int longitudMensaje = Integer.parseInt(trama.substring(4, HEADER_BITS), 2);
        String payload = trama.substring(HEADER_BITS);

        if (longitudMensaje == 0) {
            return Resultado.error("desconocido", "-", "el header declara un mensaje de 0 bits");
        }
        if (longitudMensaje % 8 != 0) {
            return Resultado.error("desconocido", "-",
                    "la longitud declarada (" + longitudMensaje + ") no es multiplo de 8");
        }

        try {
            if (codigoAlgoritmo.equals("00")) {
                return verificarHamming(codigoBloque, longitudMensaje, payload);
            } else if (codigoAlgoritmo.equals("01")) {
                return verificarFletcher(codigoBloque, longitudMensaje, payload);
            } else {
                return Resultado.error("desconocido", "-",
                        "algoritmo no reconocido: " + codigoAlgoritmo);
            }
        } catch (IllegalArgumentException e) {
            return Resultado.error("desconocido", "-", e.getMessage());
        }
    }

    private static Resultado verificarHamming(String codigoBloque, int longitudMensaje,
            String payload) {
        int m;
        switch (codigoBloque) {
            case "00": m = 4; break;
            case "01": m = 8; break;
            case "10": m = 16; break;
            case "11": m = longitudMensaje; break;
            default:
                return Resultado.error("Hamming", "-",
                        "tamano de bloque invalido: " + codigoBloque);
        }

        String etiquetaBloque = codigoBloque.equals("11")
                ? "mensaje completo (" + m + ")"
                : String.valueOf(m);

        Hamming.Resultado hr = Hamming.verificarYCorregir(payload, m, longitudMensaje);

        String detalle;
        if (hr.erroresDetectadosSinCorregir > 0) {
            detalle = hr.bitsCorregidos + " bits corregidos, "
                    + hr.erroresDetectadosSinCorregir + " bloques con mas de un error";
        } else if (hr.bitsCorregidos > 0) {
            detalle = hr.bitsCorregidos + " bits corregidos";
        } else {
            detalle = "sin errores";
        }

        // Hamming SEC corrige un bit por bloque; con dos o mas errores el bloque
        // sale mal sin que el algoritmo pueda saberlo, asi que no se marca error.
        return Resultado.exito(hr.bitsMensaje, "Hamming", etiquetaBloque,
                hr.bitsCorregidos, detalle);
    }

    private static Resultado verificarFletcher(String codigoBloque, int longitudMensaje,
            String payload) {
        int blockSize;
        switch (codigoBloque) {
            case "00": blockSize = 8; break;
            case "01": blockSize = 16; break;
            case "10": blockSize = 32; break;
            default:
                return Resultado.error("Fletcher", "-",
                        "tamano de bloque invalido: " + codigoBloque);
        }

        int paddedLen = ((longitudMensaje + blockSize - 1) / blockSize) * blockSize;
        int esperado = paddedLen + 2 * blockSize;

        if (payload.length() < esperado) {
            return Resultado.error("Fletcher", String.valueOf(blockSize),
                    "payload incompleto: se esperaban " + esperado
                            + " bits y llegaron " + payload.length());
        }

        String datos = payload.substring(0, paddedLen);
        String checksum = payload.substring(paddedLen, esperado);

        if (!Fletcher.verificar(datos, checksum, blockSize)) {
            return Resultado.error("Fletcher", String.valueOf(blockSize),
                    "el checksum no coincide");
        }

        return Resultado.exito(datos.substring(0, longitudMensaje), "Fletcher",
                String.valueOf(blockSize), 0, "checksum valido");
    }
}
