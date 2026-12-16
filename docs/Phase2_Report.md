# Computer Networks Project 01: Phase 2 Report

**Frontend, Integration & VM Deployment** | Group 01

Repository: [https://github.com/MAbdullah-BSCS25132/CN_Project_Group_01](https://github.com/MAbdullah-BSCS25132/CN_Project_Group_01)

## 1. Overview

In this project, the browser connects to VM1, where Nginx serves the Vue frontend on port 80. Requests starting with `/api/` are forwarded to VM2, where the Gunicorn backend runs on `192.168.32.20:8000`. The backend uses PostgreSQL, which runs locally on `127.0.0.1:5432`.

We used the host-only network `192.168.32.0/24`. The laptop uses `192.168.32.1`, and DHCP is disabled. Both virtual machines use Ubuntu Server 24.04 with two network adapters: NAT for internet access and host-only for communication between the machines.

## 2. Frontend on the laptop

We developed the frontend using Vue 3 and Vite. We also used vue-router for page navigation and fetch with relative URLs for API requests. Vite forwards `/api` requests to `127.0.0.1:8000` during development.

The application includes registration, login, change password, a records form with four fields, and a records list. The contact phone is stored in encrypted form in the database.





## 3. Addressing

We assigned static IP addresses to both virtual machines on the host-only network.

| Hostname      | Lab IP / mask    | Gateway        | MAC (enp0s8)      | Role                      |
| ------------- | ---------------- | -------------- | ----------------- | ------------------------- |
| bscs25132-web | 192.168.32.10/24 | none (on-link) | 08:00:27:52:54:98 | VM1: Nginx + frontend     |
| bscs25132-api | 192.168.32.20/24 | none (on-link) | 08:00:27:2e:84:42 | VM2: backend + PostgreSQL |







We saved the network settings in `deploy/vm1-netplan.yaml` and `deploy/vm2-netplan.yaml`. Both VMs use static IP addresses on `enp0s8` without a gateway. The default route is provided by the NAT adapter.

## 4. Connectivity

We tested the network connection between the laptop and both virtual machines using ping.







Both VMs were able to communicate successfully over the host-only network.

## 5. Name resolution

We added an entry in VM1's `/etc/hosts` file to connect the name `api.lab.local` with VM2's IP address `192.168.32.20`.



We tested this by pinging `api.lab.local`. It successfully resolved to `192.168.32.20`.

## 6. Services (`ss -tulnp`)

We checked the running network services on both virtual machines.

On VM1, Nginx listens on port 80 and serves the frontend.



On VM2, the Gunicorn backend listens on `192.168.32.20:8000`. PostgreSQL listens only on `127.0.0.1:5432`, so it is not directly exposed to the network.



We also saved the deployment configuration files:

- `deploy/nginx-lab.conf`
- `deploy/cn-backend.service`

## 7. Integration

We opened the application in a browser using `http://192.168.32.10`. The login, record form, and records list worked successfully through Nginx.







We also tested the health endpoint through VM1. The response showed VM2's hostname and confirmed that the database connection was working with `database: true`.



## 8. Client IP through the proxy

We tested the `/api/v1/whoami` endpoint through VM1.

The backend received VM1's IP address (`192.168.32.10`) as the client IP. The laptop's IP address (`192.168.32.1`) was forwarded through the `X-Real-IP` header.



We also checked the backend logs on VM2 to confirm the request.



## 9. Reboot test

We rebooted VM2 to check whether the required services start automatically. Both PostgreSQL and the `cn-backend` service were enabled. After reboot, the backend was running on `192.168.32.20:8000`, and PostgreSQL was listening on `127.0.0.1:5432`.



We also rebooted VM1. Its static IP address (`192.168.32.10`) remained the same, and `api.lab.local` continued to resolve correctly. The frontend also opened successfully through Nginx after reboot.



After the reboot tests, we checked the health endpoint again through VM1.



## 10. Questions Q1–Q5

The answers to Q1–Q5 are provided in `phase2_q_and_a.md`.