# Phase 3 – Docker Deployment Comparison and Q&A

## Comparison: Two VMs vs Docker Containers

| Aspect | Two VMs (Phase 2–3) | Docker Containers (Phase 3) |
|---|---|---|
| IP assignment | Static IPs were manually configured using Netplan: VM1 (192.168.32.10) and VM2 (192.168.32.20). | Docker IPAM automatically assigns container IPs from the lab-net subnet (172.20.0.0/24). The web container uses the fixed IP 172.20.0.10. |
| Name resolution | The api.lab.local hostname was manually mapped in VM1's /etc/hosts file. | Docker's embedded DNS (127.0.0.11) resolves service names such as api and db on the user-defined bridge network. |
| Isolation / firewalling | Each VM has its own kernel and UFW firewall rules. VM2 allows backend access only from VM1. | Containers share the host kernel and are isolated using namespaces and the Docker bridge network. Docker manages networking rules through iptables. |
| Port exposure | Services listen on configured interfaces. UFW controls access to HTTPS on VM1 and backend port 8000 on VM2. | Docker publishes host port 443 to web container port 443 using DNAT. Backend port 8000 and database port 5432 are not published. |
| Start-up time and resources | Each VM requires a complete operating-system boot. Each VM was allocated 2 GB RAM. VM boot time: [insert measured time]. | Docker Compose startup time: [insert measured time]. Total container memory usage: [insert docker stats measurement]. |

### Q1. Which TLS version and cipher suite does your web server use?

Our web server uses TLS 1.3 for HTTPS communication.

- TLS Protocol: TLSv1.3
- Cipher Suite: TLS_AES_256_GCM_SHA384
- Certificate Subject: CN=bscs25132-web
- Certificate Issuer: CN=bscs25132-web
- Certificate Type: Self-signed
- Valid From: December 24, 2026
- Valid Until: December 24, 2027

The subject and issuer are identical, confirming that the certificate is self-signed. The certificate is valid for one year. TLS 1.3 provides encrypted communication between the client and the web server.

### Q2. Why does the browser show a certificate warning, and how can it be avoided?

The browser displays a certificate warning because our web server uses a self-signed TLS certificate. This certificate is not issued by a Certificate Authority (CA) trusted by the browser.

A Certificate Authority acts as a trusted third party that verifies certificate ownership and establishes a chain of trust. In production, a certificate issued by a trusted CA avoids this warning.

For testing, we can explicitly trust our certificate using curl:

curl --cacert web.crt https://192.168.32.10

### Q3. What is the security risk of using HTTP between VM1 and VM2?

Communication between VM1 (Nginx) and VM2 (backend API) currently uses plain HTTP. An attacker who gains access to the network path could intercept or read unencrypted traffic, including login credentials, session tokens, API data, and uploaded images.

The Secure cookie flag protects browser cookies by ensuring they are sent only over HTTPS connections. However, it does not encrypt the separate VM1-to-VM2 connection.

This internal connection can be protected by configuring HTTPS between the VMs or using a WireGuard VPN tunnel.

### Q4. What happens when a client accesses the website over HTTP instead of HTTPS?

Our Nginx server redirects HTTP requests on port 80 to HTTPS on port 443 using an HTTP 301 redirect.

The initial HTTP request is still unencrypted, so sensitive information should not be submitted over HTTP. After the redirect, communication is encrypted using TLS.

In our Docker deployment, only port 443 is published to the host, while the backend API and database ports remain internal to the Docker network.

### Q5. What is the difference between DROP and REJECT firewall rules?

A DROP rule silently discards incoming packets without sending a response. As a result, tools such as Nmap may report the port as filtered.

A REJECT rule actively sends a response, such as TCP RST or ICMP unreachable. Nmap may report the port as closed or unreachable.

UFW uses stateful connection tracking, which allows response traffic for established connections. Firewall rule order is important because the first matching rule determines how traffic is handled.

### Q6. Why does PostgreSQL appear closed before UFW rules are applied and filtered after?

PostgreSQL is configured with `listen_addresses='localhost'`, so it listens only on the loopback interface and does not accept remote connections.

Before UFW blocks the traffic, packets reaching the host may receive a TCP reset because no PostgreSQL service is listening on the external interface. Nmap can report the port as closed.

After UFW's default deny rule blocks incoming traffic, packets are silently dropped. Nmap may then report the port as filtered.

### Q7. Why configure PostgreSQL to listen only on localhost if UFW already blocks port 5432?

These are two independent security layers that provide defense in depth.

The PostgreSQL setting `listen_addresses='localhost'` ensures that the database does not accept remote network connections. UFW provides an additional network-level restriction by denying incoming traffic by default.

If one security layer is accidentally misconfigured, the other still provides protection. This follows the principle of least privilege and deny-by-default security.

## Q8. Why can containers reach each other by name on a user-defined network, but not on the default bridge?

Docker provides an embedded DNS service on user-defined bridge networks. This DNS service runs at 127.0.0.11 inside containers and resolves container names and network aliases to their IP addresses.

In our deployment, the web container can resolve service names such as api and db without manually configuring IP addresses.

The default bridge network does not provide automatic container-name resolution. Containers connected to it generally need to communicate using IP addresses unless legacy links are configured.

We verified this behavior through our experiment: name resolution failed for c1 on the default bridge, while communication with c2 succeeded on the user-defined demo-net network.

## Q9. What does NAT (port publishing) do to a packet arriving on port 443 of the host?

When a client connects to 192.168.32.30 on port 443, Docker's iptables DNAT rule in the NAT table redirects the packet to the web container at 172.20.0.10:443.

The packet is forwarded through the Docker bridge network to the web container, where Nginx handles the HTTPS request.

Connection tracking remembers the address translation and ensures that the response is translated back so the client sees it as coming from 192.168.32.30:443.

The client's source IP address is preserved, allowing Nginx to record the client address in its access logs.

Docker also uses MASQUERADE for outbound container traffic so that containers can access external networks through the host.
