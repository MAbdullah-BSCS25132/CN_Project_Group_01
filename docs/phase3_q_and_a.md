# Phase 3 – Docker Deployment Comparison and Q&A

## Comparison: Two VMs vs Docker Containers

| Aspect | Two VMs (Phase 2–3) | Docker Containers (Phase 3) |
|---|---|---|
| IP assignment | Static IPs were manually configured using Netplan: VM1 (192.168.32.10) and VM2 (192.168.32.20). | Docker IPAM automatically assigns container IPs from the lab-net subnet (172.20.0.0/24). The web container uses the fixed IP 172.20.0.10. |
| Name resolution | The api.lab.local hostname was manually mapped in VM1's /etc/hosts file. | Docker's embedded DNS (127.0.0.11) resolves service names such as api and db on the user-defined bridge network. |
| Isolation / firewalling | Each VM has its own kernel and UFW firewall rules. VM2 allows backend access only from VM1. | Containers share the host kernel and are isolated using namespaces and the Docker bridge network. Docker manages networking rules through iptables. |
| Port exposure | Services listen on configured interfaces. UFW controls access to HTTPS on VM1 and backend port 8000 on VM2. | Docker publishes host port 443 to web container port 443 using DNAT. Backend port 8000 and database port 5432 are not published. |
| Start-up time and resources | Each VM requires a complete operating-system boot. Each VM was allocated 2 GB RAM. VM boot time: [insert measured time]. | Docker Compose startup time: [insert measured time]. Total container memory usage: [insert docker stats measurement]. |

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
