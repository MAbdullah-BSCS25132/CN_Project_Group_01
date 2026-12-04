import socket
import sys

PORT = 9000
bind_ip = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
my_lan_ip = sys.argv[2] if len(sys.argv) > 2 else ""

# the listening socket
listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
listener.bind((bind_ip, PORT))
listener.listen(5)
print(f"Listening on {bind_ip}:{PORT}")

try:
    while True:
        # accept() returns a NEW connected socket + the client's address
        conn, (client_ip, client_port) = listener.accept()
        with conn:
            msg = conn.recv(1024).decode(errors="replace")
            verdict = "LOCAL" if client_ip in ("127.0.0.1", my_lan_ip) else "REMOTE"
            print(f"Client {client_ip}:{client_port} says {msg!r} -> {verdict}")
            conn.sendall(verdict.encode())
            conn.recv(1024)  # wait until the client closes (keeps it visible in ss)
except KeyboardInterrupt:
    print("\nServer stopped")
finally:
    listener.close()