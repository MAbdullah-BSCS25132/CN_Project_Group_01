# Socket Communication Report

## Test Results

| Test | Server binds to | Client connects to | Client runs on | Result |
|------|-----------------|--------------------|---------------|--------|
| 1 | 127.0.0.1 | 127.0.0.1 | Same PC | Connected, LOCAL, client IP 127.0.0.1 |
| 2 | 127.0.0.1 | 192.168.100.184 | Partner's PC | Connection refused (RST observed in tcpdump) |
| 3 | 0.0.0.0 | 192.168.100.184 | Same PC | Connected, LOCAL, client IP 192.168.100.184 |
| 4 | 0.0.0.0 | 192.168.100.184 | Partner's PC | Connected, REMOTE, client IP 192.168.100.9 |

## Q1. What identifies a TCP connection?

A TCP socket endpoint is identified by an IP address and a port number. A TCP connection is identified by four values: client IP, client port, server IP, and server port.

## Q2. What is the difference between a listening socket and a connected socket?

The listening socket waits for incoming connections using `accept()`. For every accepted client, `accept()` returns a new connected socket that is used to send and receive data.

## Q3. Why was the client IP different when connecting through the LAN IP?

When connecting to my own laptop using its LAN IP, the source IP was also its LAN IP (192.168.100.184). The loopback address (127.0.0.1) is used only when connecting through localhost.

## Q4. Why did Test 2 fail while Test 4 succeeded?

In Test 2, the server was listening only on 127.0.0.1, so it could not accept connections through the LAN interface. The OS sent an RST packet. In Test 4, binding to 0.0.0.0 allowed the server to listen on all network interfaces.

## Q5. Why should a database port not be exposed publicly?

A database should normally be accessible only to the backend application. Exposing its port publicly can allow attackers to attempt password guessing or exploit vulnerabilities.
