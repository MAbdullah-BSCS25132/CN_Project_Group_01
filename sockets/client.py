import socket
import sys

if len(sys.argv) < 2:
    sys.exit("usage: python client.py <server_ip> [message] [hold]")

server_ip = sys.argv[1]
message = sys.argv[2] if len(sys.argv) > 2 else "hello"
hold = "hold" in sys.argv[3:]

try:
    with socket.create_connection((server_ip, 9000), timeout=5) as s:
        s.sendall(message.encode())
        print("Server replied:", s.recv(1024).decode())
        if hold:
            input("Connected. Run ss -tnp in another terminal, then press Enter...")
except OSError as e:
    print("Connection failed:", e)