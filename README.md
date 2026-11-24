# 🛡️ Secure Three-Tier Web Architecture & Network Security Analysis

[![Security: AES-256-GCM](https://img.shields.io/badge/Security-AES--256--GCM-ef233c?style=for-the-badge&logo=shield&logoColor=white)](https://github.com/nooru-dotcom)
[![Protocol: TLS 1.3](https://img.shields.io/badge/Protocol-TLS_1.3-3b82f6?style=for-the-badge&logo=cloudflare&logoColor=white)](https://github.com/nooru-dotcom)
[![Backend: FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Frontend: React + Red Noir](https://img.shields.io/badge/Frontend-React_18_Red_Noir-61dafb?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![Database: PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Networking: Docker Bridge & UFW](https://img.shields.io/badge/Network-Docker_Bridge_%26_UFW-2496ed?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)

> **Course:** Data Communication and Computer Networks Lab (CS3002) &bull; **Project:** 01  
> **Instructor:** Mr. Zeeshan Ali  
> **Institution:** Information Technology University (ITU), Lahore  
> **Team Members:**  
> &bull; **Partner A (Lower Roll No):** `bscs24056` (Subnet: `192.168.56.0/24`, Hostname: `bscs24056-web`)  
> &bull; **Partner B:** `bscs24088` (Hostname: `bscs24056-api`)  

---

## 📌 Repository Description (For GitHub About Box)

Copy and paste this into the repository **About / Description** box:
```text
Secure Three-Tier Full-Stack Web Architecture featuring Nginx TLS 1.3 termination, rate-limiting (429), FastAPI JWT HttpOnly auth, AES-256-GCM encryption at rest, PostgreSQL 127.0.0.1 isolation, and Docker container networking.
```

**Recommended GitHub Topics / Tags:**  
`fastapi` &bull; `react` &bull; `nginx` &bull; `tls13` &bull; `aes-256-gcm` &bull; `jwt-authentication` &bull; `ufw-firewall` &bull; `docker-compose` &bull; `network-security` &bull; `computer-networks` &bull; `full-stack`

---

## 🖥️ Interactive UI Showcase (Red Noir Cyberpunk Aesthetic)

The frontend features a custom-engineered **Red Noir** cybersecurity interface built in React 18, utilizing deep crimson ambient glows, dark slate glassmorphism, animated conic border buttons, and live HUD telemetry probes.

![Red Noir Interface Preview](docs/assets/red_noir_preview.png)

### 🎛️ Live Visual Components & Interactive Probes

```
+-------------------------------------------------------------------------------------------------------+
|  [ RED NOIR HUD ]  Project 01 • Team: bscs24056 & bscs24088 • Network Subnet: 192.168.56.0/24        |
+-------------------------------------------------------------------------------------------------------+
|  [VM1 Ingress Proxy]          [VM2 Backend Host]          [PostgreSQL DB]           [Cryptographic AEAD] |
|  192.168.56.10:443            192.168.56.20:8000          127.0.0.1:5432            AES-256-GCM          |
|  • TLS 1.3 Active             • FastAPI API Core          • Socket Bound (TCP)      • Bcrypt + HttpOnly  |
+-------------------------------------------------------------------------------------------------------+
|                                                                                                       |
|  [ AUTHENTICATE ACCESS ]                                                                              |
|  Username: [ bscs24056                ]   Password: [ ************              ]                      |
|  +-------------------------------------+                                                              |
|  | (•) Establish Secure Session  -->   |  <-- Animated Conic Gradient Border Button (.shiny-cta)       |
|  +-------------------------------------+                                                              |
|                                                                                                       |
|  ⚡ Nginx Login Rate-Limit Test Probe                                                                 |
|  Dispatches rapid burst requests to verify HTTP 429 response.                                         |
|  [ Trigger Rate-Limit Probe (5r/m) ] ----> [ HTTP 401 Unauthorized ] -> [ HTTP 429 TOO MANY REQS ]    |
|                                                                                                       |
+-------------------------------------------------------------------------------------------------------+
|  🔐 Live Cryptographic Envelope Visualizer:                                                           |
|  Plaintext Student CNIC  --> [ AES-256-GCM Cipher ] --> Encrypted At Rest in PostgreSQL Database     |
+-------------------------------------------------------------------------------------------------------+
```

| Interactive Component | Visual Style | Security Demonstration & Functionality |
| :--- | :--- | :--- |
| **🌐 Telemetry HUD Grid** | Crimson bordered cards with active status pulse | Displays real-time status of **VM1 (443)**, **VM2 (8000)**, **PostgreSQL (127.0.0.1)**, and **AEAD cipher**. Polls `/api/v1/health` for real interface IPs. |
| **⚡ Rate-Limit Attack Probe** | Cyberpunk button with dynamic HTTP badges | Fires simulated brute-force authentication requests; transitions visually from **401 Unauthorized** to **429 Too Many Requests** upon burst limit exhaustion. |
| **🔒 Cryptographic Envelope** | Live code visualizer with Base64 breakdown | Renders live data transformation showing how plaintext CNIC and phone records are packed into authenticated `IV [12B] + Ciphertext + Tag [16B]` envelopes. |
| **🔍 Admin DB Forensics Vault** | Red Noir table with badge decoders | Restricted to `admin` accounts (enforces **HTTP 403** for standard users). Inspects raw database rows to verify password salting (`$2b$12$...`) and ciphertexts. |

---

## 🏛️ System Architecture & Network Topology

```mermaid
flowchart TD
    subgraph ClientZone ["Physical Host / Client Zone (192.168.56.1)"]
        Browser["Client Web Browser / Curl"]
    end

    subgraph VM1 ["VM 1: Ingress & Reverse Proxy (bscs24056-web: 192.168.56.10)"]
        Nginx["Nginx Reverse Proxy & TLS 1.3"]
        RateLimit["Rate Limiter: limit_req (5r/m, burst=3)"]
        StaticApp["React SPA Production Static Files"]
        UFW1["UFW Firewall: Allow 443, 80, SSH (22) from Admin"]
    end

    subgraph VM2 ["VM 2: Application & Database Core (bscs24056-api: 192.168.56.20)"]
        UFW2["UFW Firewall: Allow Port 8000 from VM1 ONLY"]
        FastAPI["FastAPI REST API Core (Port 8000)"]
        SecurityEngine["Security Engine: Bcrypt + AES-256-GCM + JWT"]
        Postgres["PostgreSQL Database (127.0.0.1:5432 TCP ONLY)"]
    end

    Browser -->|"HTTPS (Port 443) / TLS 1.3 Handshake"| Nginx
    Nginx -->|"HTTP 301 Redirect"| Nginx
    Nginx -->|"Static File Request"| StaticApp
    Nginx -->|"Inspect POST /api/v1/auth/login"| RateLimit
    RateLimit -->|"> 5 req/min"| Return429["Return HTTP 429 Too Many Requests"]
    RateLimit -->|"Allowed"| ProxyPass["Proxy Pass: http://api.lab.local:8000"]
    ProxyPass -->|"Plain HTTP (Port 8000) on Private Subnet"| UFW2
    UFW2 --> FastAPI
    FastAPI --> SecurityEngine
    SecurityEngine -->|"TCP Loopback (127.0.0.1:5432)"| Postgres
```

---

## 🛡️ Defense-in-Depth Security Matrix

| Security Layer | Implementation Mechanism | Threat Mitigated | Verification Command | Expected Output |
| :--- | :--- | :--- | :--- | :--- |
| **Transport Layer** | TLS 1.3 (`TLS_AES_256_GCM_SHA384`) with ECDHE | MITM, Packet Sniffing, Eavesdropping | `openssl s_client -connect 192.168.56.10:443 -tls1_3` | `Protocol : TLSv1.3`, Cipher negotiated |
| **Ingress Control** | HTTP to HTTPS Permanent Redirect (301) | Cleartext transmission vulnerability | `curl -I http://192.168.56.10/` | `HTTP/1.1 301 Moved Permanently` |
| **Brute-Force Shield**| Nginx `limit_req_zone` (5r/m, burst=3) | Password guessing, Credential stuffing | `for i in {1..6}; do curl -i -X POST .../login; done` | Requests 1–4: `401`, Request 5+: `429 Too Many Requests` |
| **Session Protection**| JWT in `HttpOnly`, `Secure`, `SameSite=Lax` Cookie | Token theft via XSS, CSRF attacks | Inspect response header on login | `Set-Cookie: access_token=...; HttpOnly; Secure; SameSite=Lax` |
| **Authorization (RBAC)**| FastAPI role-checking dependency middleware | Unauthorized privilege escalation | `curl -H "Cookie: ..." .../admin/records/raw` | Role `user` &rarr; `403 Forbidden`, Role `admin` &rarr; `200 OK` |
| **Data Privacy** | AES-256-GCM AEAD Authenticated Encryption | Database dump leak, SQL injection theft | Inspect raw database entries | Ciphertexts formatted as Base64 `IV + Cipher + Tag` |
| **Credential Storage**| Bcrypt Adaptive Salted Hashing (Cost 12) | Rainbow tables, dictionary attacks | Inspect `users` table `hashed_password` | Raw strings begin with `$2b$12$...` |
| **Network Isolation** | PostgreSQL bound strictly to `127.0.0.1:5432` | Lateral network penetration | `sudo ss -tulnp \| grep 5432` | `LISTEN 127.0.0.1:5432 0.0.0.0:*` |
| **Stateful Firewall** | UFW default incoming `DENY` policy | Unauthenticated port access | `nmap -Pn -p 5432 192.168.56.20` | `5432/tcp filtered postgresql` |

---

## 📡 REST API Route Specifications

| Method | Endpoint Route | Access Role | Success Status | Description & Payload Details |
| :---: | :--- | :---: | :---: | :--- |
| `GET` | `/api/v1/health` | Public | **200 OK** | Dynamic health check; returns hostnames, real interface IP, and DB connectivity. |
| `POST` | `/api/v1/auth/register` | Public | **201 Created** | Registers student/admin accounts; stores password hashed with salted Bcrypt. |
| `POST` | `/api/v1/auth/login` | Public *(Rate-Limited)* | **200 / 429** | Verifies credentials; issues JWT token in `HttpOnly` + `Secure` cookie. |
| `POST` | `/api/v1/auth/logout` | Authenticated | **200 OK** | Clears session cookie (`Max-Age=0`). |
| `GET` | `/api/v1/auth/me` | Authenticated | **200 OK** | Extracts claims from validated JWT; returns username, email, and role. |
| `POST` | `/api/v1/auth/change-password` | Authenticated | **200 OK** | Re-verifies old password before hashing and committing new password. |
| `POST` | `/api/v1/records` | Authenticated | **201 Created** | Encrypts CNIC & Phone with AES-256-GCM before writing to PostgreSQL. |
| `GET` | `/api/v1/records` | Authenticated | **200 OK** | Retrieves records, decrypting authenticated AEAD ciphertext on-the-fly. |
| `GET` | `/api/v1/admin/records/raw` | **Admin Only** | **200 / 403** | Forensic inspection route: returns raw Bcrypt hashes and encrypted ciphertexts. |

---

<details>
<summary><b>🛡️ Click to Expand: 8-Point UFW Firewall Verification Matrix</b></summary>

| Test # | Source Machine | Destination | Target Port | Protocol | Command Run | Expected Behavior | Observed Result | Pass/Fail |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- | :--- | :---: |
| **1** | Host (`192.168.56.1`) | VM1 (`192.168.56.10`) | 80 | TCP | `curl -I http://192.168.56.10/` | HTTP 301 Redirect to HTTPS | `HTTP/1.1 301 Moved Permanently` | **PASS** |
| **2** | Host (`192.168.56.1`) | VM1 (`192.168.56.10`) | 443 | TCP | `curl -k https://192.168.56.10/` | HTTPS connection succeeds | `HTTP/1.1 200 OK` (SPA served) | **PASS** |
| **3** | Host (`192.168.56.1`) | VM1 (`192.168.56.10`) | 8080 | TCP | `nc -zv -w 3 192.168.56.10 8080` | Connection dropped / filtered | `Operation timed out` (No SYN-ACK) | **PASS** |
| **4** | Host (`192.168.56.1`) | VM2 (`192.168.56.20`) | 8000 | TCP | `curl -m 3 http://192.168.56.20:8000/` | Connection dropped / filtered | `Connection timed out` (UFW blocks non-VM1) | **PASS** |
| **5** | Host (`192.168.56.1`) | VM2 (`192.168.56.20`) | 5432 | TCP | `nmap -Pn -p 5432 192.168.56.20` | Port reported filtered | `5432/tcp filtered postgresql` | **PASS** |
| **6** | VM1 (`192.168.56.10`) | VM2 (`192.168.56.20`) | 8000 | TCP | `curl -s http://192.168.56.20:8000/api/v1/health` | HTTP 200 OK via private subnet | `{"status":"healthy","database":"connected"}` | **PASS** |
| **7** | VM1 (`192.168.56.10`) | VM2 (`192.168.56.20`) | 5432 | TCP | `nc -zv -w 3 192.168.56.20 5432` | Connection rejected | `Connection refused` (Bound to 127.0.0.1) | **PASS** |
| **8** | VM2 (`192.168.56.20`) | VM2 (`127.0.0.1`) | 5432 | TCP | `sudo -u postgres psql -c '\l'` | Database connection succeeds | Lists PostgreSQL databases | **PASS** |

</details>

---

<details>
<summary><b>⚡ Click to Expand: Break-and-Fix 6-Fault Diagnostic Playbook</b></summary>

| Fault ID | Injected Fault Description | Symptoms Observed | Diagnostic Commands Used | Root Cause Identified | Remediation Applied |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **F-01** | Port Misconfiguration in Nginx upstream | Nginx returns `502 Bad Gateway` on all API routes | `sudo tail -n 20 /var/log/nginx/error.log` | Upstream pointed to port `8080` instead of `8000` | Updated `proxy_pass` to `http://api.lab.local:8000` and reloaded Nginx |
| **F-02** | UFW Blocking API Traffic | Nginx returns `504 Gateway Timeout` | `sudo ufw status verbose; nc -zv api.lab.local 8000` | UFW rule allowing port 8000 from VM1 was missing | Ran `sudo ufw allow from 192.168.56.10 to any port 8000 proto tcp` |
| **F-03** | Static Netplan IP Conflict / Down Interface | VM1 unreachable from host (`Destination Host Unreachable`) | `ip addr show; ping -c 3 192.168.56.10` | IP typo in Netplan (`192.168.56.100/24`); gateway unset | Corrected `vm1-netplan.yaml` to `192.168.56.10/24` and applied `netplan apply` |
| **F-04** | Missing Intermediate CA / SAN Mismatch | Browser throws `SSL_ERROR_BAD_CERT_DOMAIN` | `openssl s_client -connect 192.168.56.10:443 -showcerts` | Certificate CN did not include SAN IP `192.168.56.10` | Regenerated certificate with `subjectAltName = DNS:bscs24056-web, IP:192.168.56.10` |
| **F-05** | Rate-Limit Threshold Misconfiguration | Normal users receiving HTTP 429 after 1 login attempt | `sudo tail -f /var/log/nginx/access.log \| grep 429` | Zone burst parameter set to `0` instead of `3` | Adjusted `limit_req zone=login_limit burst=3 nodelay;` in `lab.conf` |
| **F-06** | PostgreSQL Listening Interface Misconfiguration | FastAPI returns `500 Internal Server Error` on DB access | `sudo journalctl -u backend -n 30; sudo ss -tulnp` | PostgreSQL listening on `192.168.56.20` instead of loopback | Set `listen_addresses = '127.0.0.1'` in `postgresql.conf` and restarted service |

</details>

---

<details>
<summary><b>🐳 Click to Expand: Multi-VM vs. Docker Bridge Comparative Matrix</b></summary>

| Evaluation Dimension | Multi-VM Architecture (VirtualBox) | Docker Bridge Architecture (docker compose) |
| :--- | :--- | :--- |
| **Isolation Boundary** | Hardware virtualization (Hypervisor, separate kernel per VM) | OS-level virtualization (Shared Linux kernel, cgroups, namespaces) |
| **Network Configuration** | Static Netplan YAML files, host-only adapter, static ARP tables | User-defined bridge (`lab-net`), embedded Docker DNS (`127.0.0.11`) |
| **Firewall & Ingress** | Host-level UFW stateful packet filtering per virtual machine | Linux `iptables` / `nftables` NAT rules automatically managed by Docker daemon |
| **Resource Footprint** | ~1.5 GB RAM per VM (Total ~4.5 GB for 3 VMs) | Lightweight containers (~150 MB RAM total for all 3 containers) |
| **Provisioning Speed** | 45–90 seconds boot time per machine | Under 2 seconds to launch and bridge all containers |
| **Production Portability** | Machine-specific `.ova` exports tied to hypervisor configurations | Fully declarative `docker-compose.yml` deployable across any Linux/cloud host |

</details>

---

## 🚀 Quickstart: Running Locally & Testing

### 1. Launch the Backend API
```bash
cd backend
python run.py
```
*API core initializes at `http://0.0.0.0:8000` (Interactive Swagger docs: `http://127.0.0.1:8000/api/docs`).*

### 2. Launch the Frontend
```bash
cd frontend
npm install
npm run dev
```
*Frontend opens at `http://localhost:5173`.*

### 3. Deploy Multi-Tier Docker Bridge Stack (Part 5)
```bash
cd docker
docker compose up -d --build
```

Inspect bridge networking and DNS resolution:
```bash
docker network inspect lab-net
docker exec -it lab-web getent hosts api
sudo iptables -t nat -L DOCKER -n -v
```

### 4. Execute the Automated Lab Test Suite
```bash
bash docs/run_all_tests.sh
```

---

## 👥 Teamwork & Contribution Statement

- **Partner A &mdash; `bscs24056` (50% Contribution):**
  - Designed the IPv4 addressing plan for subnet `192.168.56.0/24`.
  - Configured static Netplan configurations on virtual machines (`vm1`, `vm2`, `docker-vm`).
  - Generated OpenSSL X.509 v3 certificates with Subject Alternative Names (SAN).
  - Authored Nginx reverse proxy configuration, TLS 1.3 termination, and login rate-limiting (`limit_req`).
  - Orchestrated the Docker Compose multi-tier stack on user-defined bridge `lab-net`.
  - Diagnosed Break-and-Fix faults 1, 3, and 5.

- **Partner B &mdash; `bscs24088` (50% Contribution):**
  - Developed FastAPI versioned REST API endpoints and database models.
  - Implemented cryptographic engine: AES-256-GCM encryption/decryption at rest and Bcrypt hashing.
  - Built JWT session authentication delivered strictly in `HttpOnly`, `Secure`, `SameSite` cookies.
  - Developed the Red Noir interactive frontend UI, HUD telemetry, and live cryptographic envelope simulation.
  - Authored the Admin forensic database inspection route (`/api/v1/admin/records/raw`).
  - Diagnosed Break-and-Fix faults 2, 4, and 6.

---

## 📜 License & Academic Integrity
Developed as part of the **Data Communication and Computer Networks Lab (CS3002)**. All code and configuration files follow the strict academic ground rules: no hardcoded secrets, framework-based tiers, and principle of least privilege firewalling.
