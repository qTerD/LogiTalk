from socket import *
import threading

HOST = "0.0.0.0"      # Приймати підключення з будь-якої IP-адреси
PORT = 12334

server = socket(AF_INET, SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = []

print(f"Сервер запущено на порту {PORT}")

def handle(client):
    while True:
        try:
            data = client.recv(4096)
            if not data:
                break

            # Надіслати повідомлення всім клієнтам
            for c in clients:
                if c != client:
                    c.sendall(data)

        except:
            break

    clients.remove(client)
    client.close()

while True:
    client, addr = server.accept()
    print("Підключився:", addr)
    clients.append(client)
    threading.Thread(target=handle, args=(client,), daemon=True).start()