#!/usr/bin/env bash
# db-setup.sh: Configures PostgreSQL strictly for 127.0.0.1 on VM2
set -e

sudo -u postgres psql << EOF
CREATE DATABASE appdb;
CREATE USER appuser WITH ENCRYPTED PASSWORD 'apppassword123';
GRANT ALL PRIVILEGES ON DATABASE appdb TO appuser;
ALTER DATABASE appdb OWNER TO appuser;
EOF

# Ensure PostgreSQL listens ONLY on 127.0.0.1
PG_CONF=$(sudo find /etc/postgresql/ -name "postgresql.conf" | head -n 1)
sudo sed -i "s/#listen_addresses = 'localhost'/listen_addresses = '127.0.0.1'/g" "$PG_CONF"
sudo sed -i "s/listen_addresses = '\*'/listen_addresses = '127.0.0.1'/g" "$PG_CONF"

sudo systemctl restart postgresql
echo "PostgreSQL setup complete. Bound to 127.0.0.1"
sudo ss -tulnp | grep 5432
