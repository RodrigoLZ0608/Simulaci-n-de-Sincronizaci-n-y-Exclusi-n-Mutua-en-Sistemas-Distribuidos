import socket
import tkinter as tk
from tkinter import messagebox


class LamportClock:
    def __init__(self):
        self.time = 0

    def tick(self):
        self.time += 1
        return self.time

    def receive(self, received_time):
        self.time = max(self.time, received_time) + 1
        return self.time

    def get_time(self):
        return self.time


class ClienteApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Cliente Reloj de Lamport")
        self.clock = LamportClock()

        self.SERVER_IP = "161.132.37.85"  # Cambia por tu IP del servidor
        self.PORT = 5000

        # Interfaz
        tk.Label(master, text="Nombre del Cliente:").grid(row=0, column=0)
        self.nombre_cliente = tk.Entry(master)
        self.nombre_cliente.grid(row=0, column=1)

        tk.Button(master, text="Solicitar Acceso", command=self.solicitar_acceso).grid(row=1, column=0, columnspan=2, pady=5)

        self.log = tk.Text(master, width=70, height=20)
        self.log.grid(row=2, column=0, columnspan=2)

        tk.Button(master, text="Salir", command=master.quit).grid(row=3, column=0, columnspan=2, pady=5)

    def solicitar_acceso(self):
        nombre = self.nombre_cliente.get().strip()

        if not nombre:
            messagebox.showwarning("Advertencia", "Por favor ingrese el nombre del cliente.")
            return

        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect((self.SERVER_IP, self.PORT))

                send_time = self.clock.tick()
                mensaje = f"REQUEST,{send_time}\n"

                self.log.insert(tk.END, f"[{nombre}] Enviado: {mensaje.strip()}\n")
                s.sendall(mensaje.encode())

                respuesta = s.recv(2048).decode().strip()

                if respuesta:
                    # Dividir la respuesta en datos y log del servidor
                    if '|' in respuesta:
                        datos, log_servidor = respuesta.split('|', 1)
                    else:
                        datos = respuesta
                        log_servidor = "Sin log del servidor."

                    tipo, tiempo = datos.split(",")

                    nuevo_tiempo = self.clock.receive(int(tiempo))

                    self.log.insert(tk.END, f"[{nombre}] Recibido: {datos} | Reloj lógico actualizado: {nuevo_tiempo}\n")
                    self.log.insert(tk.END, "\n--- Log del Servidor ---\n")
                    self.log.insert(tk.END, log_servidor + "\n")
                    self.log.insert(tk.END, "-------------------------\n\n")

                else:
                    self.log.insert(tk.END, f"[{nombre}] No hubo respuesta del servidor.\n")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo conectar: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ClienteApp(root)
    root.mainloop()
