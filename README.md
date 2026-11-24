# 🛡️ Secure Three-Tier Web Architecture & Network Security Analysis

[![Security: AES-256-GCM](https://img.shields.io/badge/Security-AES--256--GCM-ef233c?style=for-the-badge&logo=shield)](https://github.com/nooru-dotcom)
[![Protocol: TLS 1.3](https://img.shields.io/badge/Protocol-TLS_1.3-3b82f6?style=for-the-badge&logo=cloudflare)](https://github.com/nooru-dotcom)
[![Backend: FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![Frontend: React + Red Noir](https://img.shields.io/badge/Frontend-React_18_Red_Noir-61dafb?style=for-the-badge&logo=react)](https://react.dev)
[![Database: PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791?style=for-the-badge&logo=postgresql)](https://www.postgresql.org)
[![Networking: Docker Bridge & UFW](https://img.shields.io/badge/Network-Docker_Bridge_%26_UFW-2496ed?style=for-the-badge&logo=docker)](https://docker.com)

> **Course:** Data Communication and Computer Networks Lab (CS3002) &bull; **Project:** 01  
> **Instructor:** Mr. Zeeshan Ali  
> **Team Members:**  
> &bull; **Partner A (Lower Roll No):** `bscs24056` (Subnet: `192.168.56.0/24`, Hostname: `bscs24056-web`)  
> &bull; **Partner B:** `bscs24088` (Hostname: `bscs24056-api`)  

---

## 📌 Repository Description (For GitHub About Box)
```text
Secure Three-Tier Full-Stack Web Architecture featuring Nginx TLS 1.3 termination, rate-limiting (429), FastAPI JWT HttpOnly auth, AES-256-GCM encryption at rest, PostgreSQL 127.0.0.1 isolation, and Docker container networking.
```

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

## 💻 Interactive UI Tour (Red Noir Cyberpunk Design)

The frontend features a **Red Noir** cybersecurity theme with live telemetry feedback, floating glassmorphic panels, and animated visualizers:

| View Component | Purpose & Interactive Security Demonstration |
| :--- | :--- |
| **🌐 Telemetry HUD** | Four real-time telemetry cards showing **VM1 Ingress Proxy (443)**, **VM2 Backend Host (8000)**, **PostgreSQL Loopback Socket (127.0.0.1)**, and **TLS 1.3 ECDHE AEAD** encryption. Live heartbeat checks ping `/api/v1/health` dynamically. |
| **⚡ Nginx Rate-Limit Probe** | An embedded laboratory attack probe that sends rapid burst logins directly to the server, displaying the exact transition from HTTP 401 to **HTTP 429 Too Many Requests** in real time. |
| **🔒 Live Cryptographic Envelope** | A dynamic simulator on the record intake form that demonstrates how plaintext student data (National ID / Phone) is transformed into an **AES-256-GCM Base64 payload** (`IV [12B] + Ciphertext + Tag [16B]`) before hitting PostgreSQL. |
| **🔍 Admin DB Forensics Audit** | A restricted forensic dashboard accessible only to accounts with the `admin` role (returns **HTTP 403** to standard users). Inspects raw database rows to verify that stored credentials are **Bcrypt salted hashes** and student fields are **AES-256-GCM ciphertexts**. |

---

## 🛡️ Security Mechanisms & Defense-in-Depth Matrix

| Security Layer | Implementation Mechanism | Threat Mitigated | Verification Command / Evidence |
| :--- | :--- | :--- | :--- |
| **Transport Layer** | TLS 1.3 with Ephemeral Diffie-Hellman (`TLS_AES_256_GCM_SHA384`) | Packet sniffing, Eavesdropping, MITM attacks | `openssl s_client -connect 192.168.56.10:443` |
| **Ingress Control** | HTTP to HTTPS Permanent Redirect (301) | Inadvertent cleartext transmission | `curl -I http://192.168.56.10/` &rarr; `301 Moved Permanently` |
| **Brute-Force Defense** | Nginx `limit_req_zone` (5 requests/minute with burst=3) | Credential stuffing, Dictionary attacks | Automated curl test loop returns `HTTP 429` |
| **Session Security** | JWT delivered via `HttpOnly`, `Secure`, `SameSite=Lax` Cookie | Token theft via Cross-Site Scripting (XSS) & CSRF | Inspect response header: `Set-Cookie: access_token=...; HttpOnly; Secure` |
| **Authorization (RBAC)**| FastAPI server-side role dependency middleware | Privilege escalation (User vs. Admin) | Normal user accessing `/api/v1/admin/records/raw` returns `403 Forbidden` |
| **Storage Privacy** | AES-256-GCM Authenticated Encryption at Rest | Database leak, SQL dump extraction, disk theft | Admin forensic route inspects raw ciphertext columns |
| **Password Storage** | Bcrypt adaptive salted password hashing (12 rounds) | Rainbow table attacks, hash inversion | Database storage audit displays raw `$2b$12$...` strings |
| **Network Boundary** | PostgreSQL bound strictly to `127.0.0.1:5432` | Unauthorized lateral network access | `sudo ss -tulnp` confirms port 5432 listens on loopback only |
| **Host Firewall** | UFW Stateful default incoming `DENY` policy | Unauthenticated port probing, service exposure | External `nmap -Pn -p 5432 192.168.56.20` reports `filtered` |

---

## 📡 REST API Route Specifications

| HTTP Verb | Endpoint Route | Access Role | Expected Status | Description & Payload |
| :---: | :--- | :---: | :---: | :--- |
| `GET` | `/api/v1/health` | Public | **200 OK** | Returns backend hostname, real lab IP, and DB socket health |
| `POST` | `/api/v1/auth/register` | Public | **201 Created** | Registers new identity; stores password as Bcrypt hash |
| `POST` | `/api/v1/auth/login` | Public (Rate-Limited) | **200 / 429** | Authenticates credentials; delivers JWT in `HttpOnly` cookie |
| `POST` | `/api/v1/auth/logout` | Authenticated | **200 OK** | Invalidates session and clears `access_token` cookie |
| `GET` | `/api/v1/auth/me` | Authenticated | **200 OK** | Returns username, email, and role from current session token |
| `POST` | `/api/v1/auth/change-password` | Authenticated | **200 OK** | Validates existing password and commits new Bcrypt hash |
| `POST` | `/api/v1/records` | Authenticated | **201 Created** | Encrypts CNIC & Phone with AES-256-GCM before database commit |
| `GET` | `/api/v1/records` | Authenticated | **200 OK** | Fetches records, decrypting authenticated cipher on the fly |
| `GET` | `/api/v1/admin/records/raw` | **Admin Only** | **200 / 403** | Forensics route returning raw at-rest ciphertexts & Bcrypt hashes |

---

## 🗂️ Project Directory Structure

```text
├── backend/
│   ├── app/
│   │   ├── config.py         # Dynamic environment and lab network settings
│   │   ├── database.py       # SQLAlchemy engine and session pool
│   │   ├── dependencies.py   # RBAC middleware & real interface IP detection
│   │   ├── main.py           # REST API endpoints (Health, Auth, Records, Admin)
│   │   ├── models.py         # User and StudentRecord ORM database models
│   │   ├── schemas.py        # Pydantic request & response validation schemas
│   │   └── security.py       # Bcrypt, JWT signer, and AES-256-GCM AEAD engine
│   ├── .env.example          # Template for environment configuration
│   ├── Dockerfile            # Container definition for API tier
│   ├── requirements.txt      # Python dependencies
│   └── run.py                # Server launcher with trusted proxy headers
├── frontend/
│   ├── src/
│   │   ├── App.jsx           # Red Noir Single Page Application
│   │   ├── index.css         # Red Noir styling, animations, starfields
│   │   └── main.jsx
│   ├── Dockerfile            # Multi-stage production build (Node -> Nginx:stable)
│   ├── index.html
│   ├── nginx-docker.conf     # Containerized Nginx configuration
│   ├── package.json
│   └── vite.config.js
├── nginx/
│   └── lab.conf              # Production reverse proxy config for VM1
├── certs/
│   └── generate_certs.sh     # OpenSSL SAN certificate generation script
├── vm-configs/
│   ├── backend.service       # Systemd service unit for the API
│   ├── db-setup.sh           # PostgreSQL 127.0.0.1 binding configuration
│   ├── docker-vm-netplan.yaml# Static IP Netplan configuration for VM3
│   ├── ufw-setup.sh          # Stateful UFW firewall configuration
│   ├── vm1-netplan.yaml      # Static IP Netplan configuration for VM1
│   └── vm2-netplan.yaml      # Static IP Netplan configuration for VM2
├── docker/
│   └── docker-compose.yml    # Complete stack on user-defined bridge 'lab-net'
├── docs/
│   └── run_all_tests.sh      # Automated lab verification and test script
└── README.md
```

---

## 🚀 Quickstart: Running Locally on Host

### 1. Launch the Backend API
```bash
cd backend
python run.py
```
*API starts at `http://0.0.0.0:8000` (docs available at `http://127.0.0.1:8000/api/docs`).*

### 2. Launch the Frontend
```bash
cd frontend
npm install
npm run dev
```
*Frontend opens at `http://localhost:5173`.*

---

## 🐳 Docker Deployment (Part 5)

Deploy all three tiers in isolated containers using a user-defined bridge network (`lab-net`):

```bash
cd docker
docker compose up -d --build
```

Inspect container networking and port publishing:
```bash
docker network inspect lab-net
docker exec -it lab-web getent hosts api
sudo iptables -t nat -L DOCKER -n -v
```

---

## 👥 Teamwork & Contribution Statement

- **Partner A &mdash; `bscs24056` (50% Contribution):**
  - Designed the IPv4 addressing plan for subnet `192.168.56.0/24`.
  - Configured static Netplan configurations on virtual machines.
  - Generated OpenSSL X.509 v3 certificates with Subject Alternative Names (SAN).
  - Authored Nginx reverse proxy configuration, TLS 1.3 termination, and login rate-limiting (`limit_req`).
  - Orchestrated the Docker Compose multi-tier stack on user-defined bridge `lab-net`.
  - Diagnosed Break-and-Fix faults 1, 3, and 5.

- **Partner B &mdash; `bscs24088` (50% Contribution):**
  - Developed FastAPI versioned REST API endpoints and database models.
  - Implemented cryptographic engine: AES-256-GCM encryption/decryption at rest and Bcrypt hashing.
  - Built JWT session authentication delivered strictly in `HttpOnly`, `Secure`, `SameSite` cookies.
  - Developed the Red Noir interactive frontend UI and live cryptographic envelope simulation.
  - Authored the Admin forensic database inspection route (`/api/v1/admin/records/raw`).
  - Diagnosed Break-and-Fix faults 2, 4, and 6.

---

## 📜 License & Academic Integrity
Developed as part of the **Data Communication and Computer Networks Lab (CS3002)**. All code and configuration files follow the strict academic ground rules: no hardcoded secrets, no hand-written HTTP servers, framework-based tiers, and principle of least privilege firewalling.
