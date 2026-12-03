# 🛡️ Project 01: Secure Full-Stack Web Application

[![Security: AES-256-GCM](https://img.shields.io/badge/Security-AES--256--GCM-ef233c?style=for-the-badge&logo=shield&logoColor=white)](https://github.com/nooru-dotcom/secure-fullstack-network-analysis)
[![Protocol: TLS 1.3](https://img.shields.io/badge/Protocol-TLS_1.3-3b82f6?style=for-the-badge&logo=cloudflare&logoColor=white)](https://github.com/nooru-dotcom/secure-fullstack-network-analysis)
[![Backend: FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Frontend: React + Red Noir](https://img.shields.io/badge/Frontend-React_18_Red_Noir-61dafb?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![Database: PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Networking: Docker Bridge & UFW](https://img.shields.io/badge/Network-Docker_Bridge_%26_UFW-2496ed?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)

> **Course:** Data Communication and Computer Networks Lab (CS3002) &bull; **Project:** 01  
> **Lab Subnet:** `192.168.56.0/24` (Derived from Partner A's last two digits: `XX = 56`)  
> **Hostnames:** `bscs24056-web` (`192.168.56.10`), `bscs24056-api` (`192.168.56.20`), `bscs24056-docker` (`192.168.56.30`)  
> **Team Members:**  
> &bull; **Partner A (Lower Roll No):** `bscs24056`  
> &bull; **Partner B:** `bscs24088`  

---

## 🖥️ Interactive UI Showcase (Red Noir Cyberpunk Design)

The frontend features a custom-engineered **Red Noir** cybersecurity interface built in React 18, utilizing deep crimson ambient glows, dark glassmorphism, animated conic border buttons, and live HUD telemetry probes.

![Red Noir Interface Preview](docs/assets/red_noir_preview.png)

```
+-------------------------------------------------------------------------------------------------------+
|  [ RED NOIR HUD ]  Project 01 • Team: bscs24056 & bscs24088 • Network Subnet: 192.168.56.0/24        |
+-------------------------------------------------------------------------------------------------------+
|  [VM1 Ingress Proxy]          [VM2 Backend Host]          [PostgreSQL DB]           [Cryptographic AEAD] |
|  192.168.56.10:443            192.168.56.20:8000          127.0.0.1:5432            AES-256-GCM          |
|  • TLS 1.3 Active             • FastAPI API Core          • Socket Bound (TCP)      • Bcrypt + HttpOnly  |
+-------------------------------------------------------------------------------------------------------+
|  [ AUTHENTICATE ACCESS ]                                                                              |
|  Username: [ bscs24056                ]   Password: [ ************              ]                      |
|  +-------------------------------------+                                                              |
|  | (•) Establish Secure Session  -->   |  <-- Animated Conic Gradient Border Button (.shiny-cta)       |
|  +-------------------------------------+                                                              |
|  ⚡ Nginx Login Rate-Limit Test Probe                                                                 |
|  [ Trigger Rate-Limit Probe (5r/m) ] ----> [ HTTP 401 Unauthorized ] -> [ HTTP 429 TOO MANY REQS ]    |
+-------------------------------------------------------------------------------------------------------+
```

| Interactive Component | Security Demonstration & Functionality |
| :--- | :--- |
| **🌐 Telemetry HUD Grid** | Displays real-time status of **VM1 (443)**, **VM2 (8000)**, **PostgreSQL (127.0.0.1)**, and **AEAD cipher**. Polls `/api/v1/health` for live interface IPs. |
| **⚡ Rate-Limit Attack Probe** | Fires rapid login requests to verify Nginx `limit_req` transitioning from **401 Unauthorized** to **429 Too Many Requests**. |
| **🔒 Cryptographic Envelope** | Shows how plaintext CNIC and phone records are packed into authenticated `IV + Ciphertext + Tag` AES-256-GCM payloads. |
| **🔍 Admin DB Forensics Vault** | Restricted to `admin` accounts (**403 Forbidden** for `user`). Inspects raw database rows to verify Bcrypt hashes and ciphertexts. |

---

## 🏛️ System Architecture & Network Topology

```mermaid
flowchart TD
    Browser["Client Web Browser / Curl (192.168.56.1)"]

    subgraph VM1["VM 1: Ingress & Reverse Proxy (bscs24056-web: 192.168.56.10)"]
        Nginx["Nginx Reverse Proxy & TLS 1.3"]
        RateLimit["Rate Limiter: limit_req 5r/m, burst=3"]
        StaticApp["React SPA Production Static Files"]
        UFW1["UFW: Allow 443, 80, SSH 22"]
    end

    subgraph VM2["VM 2: Application & Database Core (bscs24056-api: 192.168.56.20)"]
        UFW2["UFW: Allow Port 8000 from VM1 ONLY"]
        FastAPI["FastAPI REST API Core (Port 8000)"]
        SecurityEngine["Bcrypt + AES-256-GCM + JWT"]
        Postgres["PostgreSQL DB (127.0.0.1:5432 ONLY)"]
    end

    Browser -->|"HTTPS 443 / TLS 1.3"| Nginx
    Nginx -->|"Static Files"| StaticApp
    Nginx -->|"POST /api/v1/auth/login"| RateLimit
    RateLimit -->|"> 5 req/min"| Return429["HTTP 429 Too Many Requests"]
    RateLimit -->|"Allowed"| UFW2
    UFW2 -->|"HTTP 8000"| FastAPI
    FastAPI --> SecurityEngine
    SecurityEngine -->|"TCP Loopback 127.0.0.1:5432"| Postgres
```

---

## 👥 Team Contribution & Responsibilities

- **Partner A (`bscs24056`):**
  - Network architecture & IP addressing design (`192.168.56.0/24`).
  - Netplan static IP configurations on virtual machines.
  - OpenSSL TLS Certificate generation with Subject Alternative Names (SAN).
  - Nginx reverse proxy configuration & login rate-limiting (`limit_req` 429 status).
  - Docker Compose orchestration (`docker-compose.yml`, user-defined bridge `lab-net`).
  - Break & Fix Fault Diagnosis: Faults 1, 3, and 5.

- **Partner B (`bscs24088`):**
  - Backend REST API development with FastAPI & PostgreSQL integration.
  - Cryptographic engineering: AES-256-GCM encryption/decryption at rest.
  - User authentication: Bcrypt password hashing & JWT cookie issuance (`HttpOnly`, `Secure`, `SameSite`).
  - Role-based authorization & Admin forensic audit route (`/api/v1/admin/records/raw`).
  - Interactive React Frontend UI/UX development with live telemetry HUD.
  - Break & Fix Fault Diagnosis: Faults 2, 4, and 6.

---

## 🗂️ Directory Structure

```text
Project01_Working/
├── backend/                  # FastAPI REST API (All Security & DB operations)
│   ├── app/
│   │   ├── config.py         # Settings loaded from environment variables
│   │   ├── database.py       # SQLAlchemy Session & Engine
│   │   ├── dependencies.py   # RBAC & Real Lab IP detection
│   │   ├── main.py           # Routes (/api/v1/health, /auth, /records, /admin)
│   │   ├── models.py         # User and StudentRecord ORM models
│   │   ├── schemas.py        # Pydantic validation models
│   │   └── security.py       # Bcrypt, JWT, AES-256-GCM cipher
│   ├── Dockerfile            # Production Backend image
│   ├── requirements.txt      # Python dependencies
│   ├── run.py                # Server runner (used by the Docker image)
│   └── .env.example          # Environment variables template
├── frontend/                 # React SPA (Vite)
│   ├── src/
│   │   ├── App.jsx           # Complete UI with Login, Register, Records & Admin Audit
│   │   ├── index.css         # Red Noir styling
│   │   └── main.jsx
│   ├── Dockerfile            # Multi-stage production build (Node -> Nginx:stable)
│   ├── nginx-docker.conf     # Nginx config inside frontend container
│   ├── package.json
│   └── vite.config.js
├── nginx/
│   └── lab.conf              # Production Nginx reverse proxy + TLS + rate-limit config for VM1
├── certs/
│   └── generate_certs.sh     # OpenSSL SAN certificate script (web | docker)
├── vm-configs/
│   ├── vm1-netplan.yaml      # Static IP config for bscs24056-web (192.168.56.10/24)
│   ├── vm2-netplan.yaml      # Static IP config for bscs24056-api (192.168.56.20/24)
│   ├── docker-vm-netplan.yaml# Static IP config for bscs24056-docker (192.168.56.30/24)
│   ├── backend.service       # Systemd unit file for VM2
│   ├── db-setup.sh           # PostgreSQL 127.0.0.1 binding and user setup
│   └── ufw-setup.sh          # UFW firewall script for VM1 and VM2
├── docker/
│   └── docker-compose.yml    # Complete Docker stack on user-defined bridge 'lab-net'
└── docs/
    ├── assets/               # UI preview assets
    └── run_all_tests.sh      # Automated lab verification test suite
```

---

## 📡 REST API (all responses are `{"status", "message", "data"}`)

| Method | Route | Access | Codes |
|---|---|---|---|
| `GET` | `/api/v1/health` | public | `200` |
| `POST` | `/api/v1/auth/register` | public (always role `user`) | `201, 400` |
| `POST` | `/api/v1/auth/login` | public, rate-limited by Nginx | `200, 400, 401, 429` |
| `POST` | `/api/v1/auth/logout` | public | `200` |
| `GET` | `/api/v1/auth/me` | logged in | `200, 401` |
| `PUT` | `/api/v1/auth/password` | logged in | `200, 400, 401` |
| `POST` | `/api/v1/records` | logged in | `201, 400, 401` |
| `GET` | `/api/v1/records` | logged in (own records; admin: all) | `200, 401` |
| `GET` / `PUT` | `/api/v1/records/{id}` | owner or admin | `200, 400, 401, 403, 404` |
| `GET` | `/api/v1/admin/users` | admin | `200, 401, 403` |
| `PATCH` | `/api/v1/admin/users/{id}/role` | admin | `200, 400, 401, 403, 404` |
| `GET` | `/api/v1/admin/records/raw` | admin (ciphertext as stored) | `200, 401, 403` |
| `DELETE` | `/api/v1/admin/records/{id}` | admin | `200, 401, 403, 404` |

Unhandled errors (for example the database going down mid-request) return `500` in the same format.

---

## 🔐 Secrets

No password, JWT secret or key is stored in this repository. Copy `backend/.env.example`
to `backend/.env` (ignored by Git) and fill in:

```bash
openssl rand -hex 48   # JWT_SECRET_KEY
openssl rand -hex 32   # AES_KEY_HEX
```

The first admin account is created at start-up from `ADMIN_USERNAME` / `ADMIN_PASSWORD`
in `.env`. Public registration can only create the role `user`; an admin can promote
others with `PATCH /api/v1/admin/users/{id}/role`.

---

<details>
<summary><b>🚀 Click to Expand: Step-by-Step Quick Deployment Guide (Multi-VM, Docker & Verification)</b></summary>

### Phase 1: VirtualBox / VMware Host Network Setup
1. Create a Host-Only Network with subnet `192.168.56.0/24`.
2. Assign Host Adapter IP: `192.168.56.1`.
3. Disable the DHCP server on this Host-Only Network.

### Phase 2: VM Configuration
1. **VM1 (Frontend):**
   - Hostname: `sudo hostnamectl set-hostname bscs24056-web`
   - Put the contents of `vm-configs/vm1-netplan.yaml` in the existing file in `/etc/netplan/`, `sudo chmod 600` it, then `sudo netplan try`.
   - Add `192.168.56.20 api.lab.local` to `/etc/hosts`.
   - Run `sudo certs/generate_certs.sh web` to generate the TLS certificate.
   - Install Nginx: `sudo apt install nginx -y`.
   - Copy `nginx/lab.conf` to `/etc/nginx/sites-available/lab`, symlink it into `/etc/nginx/sites-enabled/`, remove `default`, run `sudo nginx -t` and reload Nginx.
   - Build the frontend (`npm ci && npm run build`) and copy `dist/*` to `/var/www/app` with `scp`.
   - Run `vm-configs/ufw-setup.sh vm1`.

2. **VM2 (Backend + Database):**
   - Hostname: `sudo hostnamectl set-hostname bscs24056-api`
   - Apply `vm-configs/vm2-netplan.yaml` as above.
   - Database: `read -rs DB_PASSWORD && export DB_PASSWORD && vm-configs/db-setup.sh` (installs PostgreSQL, binds it to `127.0.0.1`, creates the user).
   - Place `backend/` in `/opt/backend/`, create a virtualenv in `/opt/backend/venv`, install `requirements.txt`.
   - Create `/opt/backend/.env` from `.env.example` with `DATABASE_URL=postgresql://appuser:<DB_PASSWORD>@127.0.0.1:5432/appdb`, `LAB_IP=192.168.56.20` and `FORWARDED_ALLOW_IPS=192.168.56.10`.
   - Service user and permissions:
     ```bash
     sudo useradd --system --home /opt/backend --shell /usr/sbin/nologin backend
     sudo chown -R root:backend /opt/backend && sudo chmod 640 /opt/backend/.env
     ```
   - Copy `vm-configs/backend.service` to `/etc/systemd/system/backend.service`, then run:
     ```bash
     sudo systemctl daemon-reload
     sudo systemctl enable --now backend
     ```
   - Run `vm-configs/ufw-setup.sh vm2`.

### Phase 3: Docker Deployment (Part 5)
On `bscs24056-docker` (`192.168.56.30`, UFW not enabled):
```bash
cp backend/.env.example backend/.env    # fill in; DATABASE_URL host is "db", LAB_IP empty
./certs/generate_certs.sh docker        # writes certs/web.crt and certs/web.key
cd docker
docker compose up -d --build
```
Only `443` is published; port 80 is closed on the Docker VM. Verify the network with:
```bash
docker network ls
docker network inspect lab-net
docker exec lab-web getent hosts api
docker exec lab-web getent hosts db
ip addr show
sudo iptables -t nat -L -n -v
curl -k https://localhost/api/v1/health
```

### Phase 4: Run Verification Tests
From the client/admin machine (`192.168.56.1`):
```bash
export ADMIN_USER=admin ADMIN_PASS='<ADMIN_PASSWORD>' TEST_USER=<user> TEST_PASS='<USER_PASSWORD>'
bash docs/run_all_tests.sh                                              # VM deployment
TARGET_IP=192.168.56.30 API_IP=192.168.56.30 bash docs/run_all_tests.sh  # Docker deployment
```

### Submission ZIP
Leave out `backend/.env`, `certs/web.key`, `node_modules/`, `backups/` and `frontend/dist/`.
Add the `ufw status verbose` / `ufw status numbered` output from both VMs.

</details>
