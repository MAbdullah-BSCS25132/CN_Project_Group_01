# Chunk 6 — UFW Firewall Test Results

| No. | Source | Destination | Test | Expected / Observed Result |
|---|---|---|---|---|
| 1 | Laptop (192.168.32.1) | VM1 (192.168.32.10) | HTTPS API health | Allowed — database true |
| 2 | Laptop | VM2 (192.168.32.20:8000) | Direct backend access | Blocked — connection timeout |
| 3 | VM1 | VM2 (192.168.32.20:8000) | Backend health | Allowed — database true |
| 4 | Laptop | VM2 (192.168.32.20:5432) | PostgreSQL access | Blocked — connection timeout |
| 5 | VM1 | VM2 (192.168.32.20:5432) | PostgreSQL access | Blocked — connection timeout |
| 6 | VM2 | localhost (127.0.0.1:5432) | PostgreSQL access | Allowed — connection successful |
| 7 | Laptop | VM1 (192.168.32.10:8080) | Unused port access | Blocked — connection timeout |

## Nmap After UFW

### VM1 (192.168.32.10)
- 22/tcp: open
- 80/tcp: open
- 443/tcp: open
- 8000/tcp: filtered
- 5432/tcp: filtered

### VM2 (192.168.32.20)
- 22/tcp: open
- 80/tcp: filtered
- 443/tcp: filtered
- 8000/tcp: filtered
- 5432/tcp: filtered

## Closed vs Filtered
- Closed: The host responds, but no service is listening on the port.
- Filtered: A firewall blocks or drops packets, so Nmap cannot determine whether the port is open or closed.
