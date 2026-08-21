import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.HashMap;
import java.util.Map;

/** Lee el .env compartido con el emisor, buscandolo hacia arriba desde el directorio actual. */
public class Config {

    private static final Map<String, String> VALORES = cargar();

    private static Path buscarEnv() {
        Path directorio = Paths.get("").toAbsolutePath();
        for (int i = 0; i < 4 && directorio != null; i++) {
            Path candidato = directorio.resolve(".env");
            if (Files.isRegularFile(candidato)) {
                return candidato;
            }
            directorio = directorio.getParent();
        }
        return null;
    }

    private static Map<String, String> cargar() {
        Map<String, String> valores = new HashMap<>();
        Path ruta = buscarEnv();
        if (ruta == null) {
            return valores;
        }

        try {
            for (String linea : Files.readAllLines(ruta, StandardCharsets.UTF_8)) {
                linea = linea.trim();
                if (linea.isEmpty() || linea.startsWith("#")) {
                    continue;
                }
                int separador = linea.indexOf('=');
                if (separador < 0) {
                    continue;
                }
                valores.put(linea.substring(0, separador).trim(),
                        linea.substring(separador + 1).trim());
            }
        } catch (IOException e) {
            System.err.println("No se pudo leer .env: " + e.getMessage());
        }
        return valores;
    }

    public static String get(String clave, String porDefecto) {
        String valor = VALORES.get(clave);
        return (valor == null || valor.isEmpty()) ? porDefecto : valor;
    }

    public static int getInt(String clave, int porDefecto) {
        String valor = get(clave, null);
        if (valor == null) {
            return porDefecto;
        }
        try {
            return Integer.parseInt(valor);
        } catch (NumberFormatException e) {
            System.err.println("Valor invalido para " + clave + " en .env, se usa " + porDefecto);
            return porDefecto;
        }
    }
}
