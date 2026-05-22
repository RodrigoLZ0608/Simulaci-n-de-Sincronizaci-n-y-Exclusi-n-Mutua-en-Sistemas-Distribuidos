import java.io.*;
import java.net.*;

public class ServerProcess {

    public static void main(String[] args) {
        LamportClock clock = new LamportClock();
        int port = 5000;

        try (ServerSocket serverSocket = new ServerSocket(port)) {
            System.out.println("Servidor escuchando en el puerto " + port + "...");

            while (true) {
                Socket clientSocket = serverSocket.accept();

                new Thread(() -> {
                    try {
                        BufferedReader in = new BufferedReader(new InputStreamReader(clientSocket.getInputStream()));
                        PrintWriter out = new PrintWriter(clientSocket.getOutputStream(), true);

                        String msg = in.readLine();
                        StringBuilder logServidor = new StringBuilder();

                        if (msg == null || !msg.contains(",")) {
                            logServidor.append("Mensaje inválido recibido. Cerrando conexión.\n");
                            System.out.print(logServidor);
                            out.println("ERROR,FormatoIncorrecto|" + logServidor);
                            clientSocket.close();
                            return;
                        }

                        String[] parts = msg.split(",");
                        if (parts.length != 2) {
                            logServidor.append("Formato de mensaje incorrecto.\n");
                            System.out.print(logServidor);
                            out.println("ERROR,FormatoIncorrecto|" + logServidor);
                            clientSocket.close();
                            return;
                        }

                        String tipo = parts[0].trim();
                        int timestamp = Integer.parseInt(parts[1].trim());

                        int nuevoReloj = clock.receive(timestamp);
                        logServidor.append("Solicitud recibida: ").append(msg)
                                   .append(" | Reloj lógico actualizado: ").append(nuevoReloj).append("\n");

                        synchronized (ServerProcess.class) {
                            logServidor.append("Otorgando acceso al recurso al cliente con timestamp ").append(timestamp).append("\n");
                            Thread.sleep(3000);
                        }

                        int tiempoEnvio = clock.tick();
                        String respuesta = "OK," + tiempoEnvio;

                        logServidor.append("Respuesta enviada: ").append(respuesta).append("\n");

                        System.out.print(logServidor);

                        out.println(respuesta + "|" + logServidor);

                        clientSocket.close();

                    } catch (Exception e) {
                        e.printStackTrace();
                    }
                }).start();
            }

        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
