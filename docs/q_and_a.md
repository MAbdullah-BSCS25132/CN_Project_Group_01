
# Phase 1 — Q&A

## Q1. What is a socket? Which 4 values identify one TCP connection?

A socket is one endpoint of a network connection. It uses an IP address and a port. A TCP connection is identified by four values: client IP, client port, server IP, and server port. This allows one server port to handle multiple clients because each connection has a different combination.

## Q2. What is the difference between a listening socket and a connected socket?

A listening socket waits for incoming connections on the server port. When a client connects, `accept()` creates a separate connected socket for that client. The server uses the connected socket to send and receive data, while the listening socket continues waiting for other clients.

## Q3. Tests 1 and 3 both run on the same PC. Why does the server see 127.0.0.1 in one and your LAN IP in the other?

In Test 1, the client connects to `127.0.0.1`, so the connection uses the loopback address. In Test 3, it connects to the PC's own LAN address (`192.168.100.184`), so the server sees that LAN address as the client IP. Both tests are local because the client and server are running on the same PC.

## Q4. Why was Test 2 refused? What does binding to 127.0.0.1 vs 0.0.0.0 mean?

In Test 2, the server listened only on `127.0.0.1`, so it accepted connections only from the same PC. The client tried to connect using the PC's LAN IP, where no server was listening. The packet capture showed a TCP SYN followed by a TCP RST. Binding to `0.0.0.0` makes the server listen on all network interfaces, allowing other computers to connect.

## Q5. Why should the database accept connections only from 127.0.0.1?

The backend and database run on the same computer, so the database does not need to accept connections from other computers. Listening only on `127.0.0.1` reduces exposure to password attacks and direct database access. Other computers must access the backend through the API, where authentication and validation are applied.
