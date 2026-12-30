# Computer Networks Project 01: Phase 3 Report

**Network Security, Docker & Submission** | Group 01

Muhammad Abdullah (BSCS-25132) and Muhammad Masoom (BSCS-25142)

Git repository: https://github.com/MAbdullah-BSCS25132/CN_Project_Group_01

## 1. Deployment overview

| Machine | Hostname | IP | Role |
|---|---|---|---|
| VM1 | bscs25132-web | 192.168.32.10 | Nginx (HTTPS), frontend |
| VM2 | bscs25132-api | 192.168.32.20 | Gunicorn backend, PostgreSQL |
| VM3 | bscs25132-docker | 192.168.32.30 | Docker Compose deployment |

Host (laptop, admin IP): 192.168.32.1.


## 1.1 Application features

The application is an accessibility tool: a logged-in user uploads an image and asks a question, a local vision model (Gemma 4 through Ollama, running on the host) answers, the answer can be read aloud with the browser's speech synthesis, and the image, question and answer are saved per user (the image on disk, the rest in PostgreSQL).

![Describe page with a real answer](evidence/ui_describe_real.png)
![History with thumbnails](evidence/ui_history_real.png)
![Model running on CPU](evidence/ollama_ps.png)
![Friendly error when the model is down (HTTP 503)](evidence/ui_model_down.png)

Design decisions: uploads are checked by their file signature (not the client's Content-Type), stored under server-generated names, served only through an authenticated endpoint, and the model server listens only on the lab-only host IP because Ollama has no authentication.

## 2. Securing the VMs

### 2.1 HTTPS

Self-signed certificate, CN and SAN = bscs25132-web and 192.168.32.10, TLS 1.2 and 1.3 only. Port 80 redirects to HTTPS with a 301.

![Certificate details](evidence/tls_cert_details.png)
![openssl s_client](evidence/tls_s_client.png)
![curl --cacert (no -k)](evidence/tls_cacert_ok.png)
![Redirect 301](evidence/redirect_301.png)
![Browser warning](evidence/browser_cert_warning.png)
![Browser padlock](evidence/browser_padlock.png)

### 2.2 Cookie flags

![Set-Cookie flags](evidence/cookie_flags.png)

### 2.3 Login rate limit (5 requests/minute, burst 3, status 429)


### 2.4 Firewall (UFW)

![VM1 ufw status](evidence/ufw_vm1_status.png)
![VM2 ufw status](evidence/ufw_vm2_status.png)

nmap before UFW:

[VM1 before UFW — Nmap output](evidence/nmap_before_vm1.txt)
[VM2 before UFW — Nmap output](evidence/nmap_before_vm2.txt)

nmap after UFW:

[VM1 after UFW — Nmap output](evidence/nmap_after_vm1.txt)
[VM2 after UFW — Nmap output](evidence/nmap_after_vm2.txt)

nmap from a third machine (the Docker VM, not the admin IP):

![Third machine VM1](evidence/nmap_thirdmachine_vm1.png)
![Third machine VM2](evidence/nmap_thirdmachine_vm2.png)

Firewall test table:

| No. | Source | Destination | Test | Observed result |
|---|---|---|---|---|
| 1 | Laptop (192.168.32.1) | VM1 (192.168.32.10) | HTTPS API health | Allowed — database true |
| 2 | Laptop | VM2 (192.168.32.20:8000) | Direct backend access | Blocked — connection timeout |
| 3 | VM1 | VM2 (192.168.32.20:8000) | Backend health | Allowed — database true |
| 4 | Laptop | VM2 (192.168.32.20:5432) | PostgreSQL access | Blocked — connection timeout |
| 5 | VM1 | VM2 (192.168.32.20:5432) | PostgreSQL access | Blocked — connection timeout |
| 6 | VM2 | localhost (127.0.0.1:5432) | PostgreSQL access | Allowed — connection successful |
| 7 | Laptop | VM1 (192.168.32.10:8080) | Unused port access | Blocked — connection timeout |

**Nmap after UFW:**

- VM1: ports 22, 80 and 443 were open; ports 8000 and 5432 were filtered.
- VM2: port 22 was open; ports 80, 443, 8000 and 5432 were filtered.

**Closed vs filtered:** Closed means the host responds but no service is listening. Filtered means a firewall blocks or drops packets, so Nmap cannot determine whether the port is open or closed.

## 3. Docker deployment (VM3)

Containers: web (nginx:stable), api (python:3.12-slim), db (postgres:16) on the user-defined bridge network lab-net; only port 443 is published.

![Docker installed](evidence/docker_installed.png)
![compose up and health check](evidence/docker_compose_up.png)
![Browser on the Docker deployment](evidence/docker_browser.png)

**Network inspection** (subnet 172.20.0.0/24, gateway 172.20.0.1, container IPs):

![docker network inspect](evidence/docker_network_inspect.png)

**Bridge interface on the host:**

![bridge address](evidence/docker_bridge_ip.png)

**Name resolution** (`getent hosts api`, `getent hosts db`):

![getent](evidence/docker_getent.png)
![default bridge vs user-defined bridge](evidence/docker_default_vs_user_bridge.png)

**NAT rule for port 443** (DNAT in the DOCKER chain):

![iptables nat](evidence/docker_iptables_dnat.png)

**Ports reachable and not reachable:**

![ports from the Docker VM](evidence/docker_ports_vm.png)
![nmap from the laptop](evidence/nmap_docker.png)

**Login, cookie flags, 401/403, rate limit on Docker:**

![cookie flags](evidence/jwt_cookie.png)
![401 and 403](evidence/status_codes.png)
![429 loop](evidence/docker_ratelimit_loop.png)
![429 log](evidence/docker_ratelimit_log.png)

**Data survives restarts, and resource use:**

![persistence](evidence/docker_persist.png)
![docker stats](evidence/docker_stats.png)

### Comparison: Two VMs vs Docker Containers

| Aspect | Two VMs (Phase 2–3) | Docker Containers (Phase 3) |
|---|---|---|
| IP assignment | Static IPs configured using Netplan: VM1 (192.168.32.10) and VM2 (192.168.32.20). | Docker IPAM assigns container IPs from lab-net (172.20.0.0/24). Web uses 172.20.0.10. |
| Name resolution | api.lab.local manually mapped in VM1's /etc/hosts. | Docker embedded DNS (127.0.0.11) resolves service names such as api and db. |
| Isolation / firewalling | Each VM has its own kernel and UFW firewall rules. | Containers share the host kernel and use namespaces, a Docker bridge network, and Docker-managed iptables rules. |
| Port exposure | UFW controls access to HTTPS on VM1 and backend port 8000 on VM2. | Only host port 443 is published; API 8000 and database 5432 are internal. |
| Start-up time and resources | Each VM was allocated 2 GB RAM. VM1 boot time: 17.649 seconds; VM2: 24.189 seconds; average: 20.919 seconds. | Fresh Docker Compose startup: 6.273 seconds. Total container memory: 172.736 MiB (web: 3.656 MiB, API: 146.4 MiB, PostgreSQL: 22.68 MiB), measured using docker stats. |

## 4. Break and fix

| Fault | Injected by | Fixed by | Symptom | Tool used (order) | Root cause | Fix | Time |
|---|---|---|---|---|---|---|---|
| [Complete after partner session] | | | | | | | |

## 5. Questions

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

### Q8. Why can containers reach each other by name on a user-defined network, but not on the default bridge?

Docker provides an embedded DNS service on user-defined bridge networks. This DNS service runs at 127.0.0.11 inside containers and resolves container names and network aliases to their IP addresses.

In our deployment, the web container can resolve service names such as api and db without manually configuring IP addresses.

The default bridge network does not provide automatic container-name resolution. Containers connected to it generally need to communicate using IP addresses unless legacy links are configured.

We verified this behavior through our experiment: name resolution failed for c1 on the default bridge, while communication with c2 succeeded on the user-defined demo-net network.

### Q9. What does NAT (port publishing) do to a packet arriving on port 443 of the host?

When a client connects to 192.168.32.30 on port 443, Docker's iptables DNAT rule in the NAT table redirects the packet to the web container at 172.20.0.10:443.

The packet is forwarded through the Docker bridge network to the web container, where Nginx handles the HTTPS request.

Connection tracking remembers the address translation and ensures that the response is translated back so the client sees it as coming from 192.168.32.30:443.

The client's source IP address is preserved, allowing Nginx to record the client address in its access logs.

Docker also uses MASQUERADE for outbound container traffic so that containers can access external networks through the host.


## 6. Contribution statement

- **Muhammad Abdullah (BSCS-25132):** Completed the Phase 3 HTTPS/TLS configuration, secure cookie and login rate limiting, UFW firewall configuration and testing, Docker deployment, evidence collection, and Phase 3 report and Q&A documentation.
- **Muhammad Masoom (BSCS-25142):** Contributed to Phase 2 documentation, including the Phase 2 report, Q1–Q5 answers, and README setup/testing instructions. Phase 3 break-and-fix work and Q5–Q9 contributions are not yet recorded in the commit history.

The contribution summary is based on the available Git commit history.
