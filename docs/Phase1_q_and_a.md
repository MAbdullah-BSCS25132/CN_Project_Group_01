Q1. What is a socket? Which 4 values identify one TCP connection?

A socket is just one end of a network connection—an IP address paired with a port number. To tell one TCP connection apart from another, the operating system tracks four values: client IP, client port, server IP, and server port. That's why a single server port can handle dozens or thousands of clients at once: each client gets a unique combination.

Q2. What is the difference between a listening socket and a connected socket?

A listening socket sits on a server port waiting for incoming connection requests. Once a client connects, accept() hands off a new, dedicated connected socket just for that conversation. The connected socket handles sending and receiving data with that client, while the listening socket goes right back to waiting for the next one.

Q3. Tests 1 and 3 both run on the same PC. Why does the server see 127.0.0.1 in one and your LAN IP in the other?

It comes down to which address the client dials. In Test 1, the client targets 127.0.0.1, keeping traffic on the loopback interface. In Test 3, it targets the machine's LAN IP (192.168.100.184), so the packet goes out with that LAN address as the source/destination and the server logs it that way. Even though both stay on the same PC, they take different local paths based on the target IP.

Q4. Why was Test 2 refused? What does binding to 127.0.0.1 vs 0.0.0.0 mean?

In Test 2, the server only listened on 127.0.0.1, so it ignored anything arriving on the LAN interface. When the client tried connecting to the LAN IP, nothing was listening there—resulting in a TCP SYN met with a RST (connection refused).
Binding to 127.0.0.1 restricts the server to local loopback traffic only, whereas binding to 0.0.0.0 tells the OS to listen across all available network interfaces on the machine (loopback, Wi-Fi, Ethernet, etc.).

Q5. Why should the database accept connections only from 127.0.0.1?

If your backend and database live on the same machine, external hosts don't need direct access to the database port. Keeping the database bound to 127.0.0.1 shrinks its attack surface—blocking outside brute-force attempts or accidental exposure on the local network. External traffic has to go through your backend API first, where authentication, authorization, and input checks happen.