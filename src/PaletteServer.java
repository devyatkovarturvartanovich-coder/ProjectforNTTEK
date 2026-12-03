import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;

public final class PaletteServer {
    private static final Map<String, int[][]> STYLES = Map.of(
        "balanced", new int[][] {{-14, 33, 30}, {-5, 39, 50}, {9, 54, 65}, {31, 65, 77}, {56, 48, 86}},
        "bright", new int[][] {{-25, 68, 37}, {0, 76, 53}, {22, 87, 62}, {49, 90, 71}, {78, 70, 83}},
        "soft", new int[][] {{-20, 33, 68}, {-8, 41, 76}, {14, 53, 82}, {36, 57, 87}, {58, 52, 92}}
    );

    private static final String HTML = "text/html; charset=utf-8";
    private static final String TEXT = "text/plain; charset=utf-8";

    public static void main(String[] args) throws IOException {
        int port = Integer.parseInt(System.getenv().getOrDefault("PORT", "8080"));
        String app = Files.readString(Path.of("app.html"))
            .replace("<html lang=\"ru\">", "<html lang=\"ru\" data-runtime=\"java\">");
        String offline = Files.readString(Path.of("index.html"));
        String css = Files.readString(Path.of("styles.css"));

        HttpServer server = HttpServer.create(new InetSocketAddress(port), 0);
        server.createContext("/", exchange -> {
            try {
                if (!exchange.getRequestMethod().equals("GET")) {
                    exchange.getResponseHeaders().set("Allow", "GET");
                    respond(exchange, 405, TEXT, "Method not allowed");
                    return;
                }
                switch (exchange.getRequestURI().getPath()) {
                    case "/", "/app.html" -> respond(exchange, 200, HTML, app);
                    case "/index.html" -> respond(exchange, 200, HTML, offline);
                    case "/styles.css" -> respond(exchange, 200, "text/css; charset=utf-8", css);
                    case "/api/palette" -> palette(exchange);
                    default -> respond(exchange, 404, TEXT, "Not found");
                }
            } finally {
                exchange.close();
            }
        });
        server.start();
        System.out.printf("PaletteServer listening on port %d%n", port);
    }

    private static void palette(HttpExchange exchange) throws IOException {
        try {
            Map<String, String> parameters = parseQuery(exchange.getRequestURI().getRawQuery());
            int[][] style = STYLES.get(parameters.getOrDefault("style", "balanced"));
            int previous = Integer.parseInt(parameters.getOrDefault("hue", "-1"));
            if (style == null || previous < -1 || previous > 359) {
                throw new IllegalArgumentException("Invalid style or hue");
            }

            int hue = Math.floorMod(previous + ThreadLocalRandom.current().nextInt(18, 343), 360);
            List<String> colors = new ArrayList<>();
            for (int[] color : style) {
                colors.add("\"" + hslToHex(hue + color[0], color[1], color[2]) + "\"");
            }
            String body = "{\"hue\":" + hue + ",\"colors\":[" + String.join(",", colors) + "]}";
            respond(exchange, 200, "application/json; charset=utf-8", body);
        } catch (IllegalArgumentException ex) {
            respond(exchange, 400, TEXT, "Invalid style or hue");
        }
    }

    private static Map<String, String> parseQuery(String query) {
        Map<String, String> fields = new HashMap<>();
        if (query == null) {
            return fields;
        }
        for (String field : query.split("&")) {
            int divider = field.indexOf('=');
            if (divider >= 0) {
                String name = URLDecoder.decode(field.substring(0, divider), StandardCharsets.UTF_8);
                String value = URLDecoder.decode(field.substring(divider + 1), StandardCharsets.UTF_8);
                fields.put(name, value);
            }
        }
        return fields;
    }

    private static String hslToHex(int hue, int saturation, int lightness) {
        double angle = Math.floorMod(hue, 360) / 30.0;
        double light = lightness / 100.0;
        double amplitude = saturation / 100.0 * Math.min(light, 1 - light);
        return "#%02X%02X%02X".formatted(
            channel(angle, light, amplitude, 0),
            channel(angle, light, amplitude, 8),
            channel(angle, light, amplitude, 4)
        );
    }

    private static long channel(double hue, double light, double amplitude, int offset) {
        double step = (offset + hue) % 12;
        double value = light - amplitude * Math.max(-1, Math.min(1, Math.min(step - 3, 9 - step)));
        return Math.round(255 * value);
    }

    private static void respond(HttpExchange exchange, int status, String type, String body) throws IOException {
        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", type);
        exchange.getResponseHeaders().set("Cache-Control", "no-store");
        exchange.sendResponseHeaders(status, bytes.length);
        exchange.getResponseBody().write(bytes);
    }
}
