#!/usr/bin/env bash
# db-setup.sh: installs PostgreSQL on VM2 and restricts it to 127.0.0.1.
#
# The password is NOT stored in this file. Pass it through the environment:
#   read -rs DB_PASSWORD && export DB_PASSWORD
#   ./db-setup.sh
# Use the same value in DATABASE_URL in /opt/backend/.env.
set -euo pipefail

DB_NAME="${DB_NAME:-appdb}"
DB_USER="${DB_USER:-appuser}"

if [ -z "${DB_PASSWORD:-}" ]; then
    echo "DB_PASSWORD is not set. See the comment at the top of this script." >&2
    exit 1
fi

sudo apt-get update
sudo apt-get install -y postgresql

# psql variables (:'pw', :"user") quote the values safely; nothing is built by
# joining strings. The password is passed on stdin so it never shows up in ps.
sudo -u postgres psql -v ON_ERROR_STOP=1 -v db="$DB_NAME" -v usr="$DB_USER" << EOF
\set pw '$(printf '%s' "$DB_PASSWORD" | sed "s/'/''/g")'
SELECT format('CREATE ROLE %I LOGIN', :'usr')
 WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'usr') \gexec
ALTER ROLE :"usr" WITH LOGIN PASSWORD :'pw';
SELECT format('CREATE DATABASE %I OWNER %I', :'db', :'usr')
 WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'db') \gexec
REVOKE ALL ON DATABASE :"db" FROM PUBLIC;
GRANT ALL PRIVILEGES ON DATABASE :"db" TO :"usr";
EOF

PG_CONF=$(sudo -u postgres psql -tAc "SHOW config_file")
PG_HBA=$(sudo -u postgres psql -tAc "SHOW hba_file")

# Listen on the loopback address only (covers commented, '*' and any other value).
sudo sed -i -E "s/^[#[:space:]]*listen_addresses[[:space:]]*=.*/listen_addresses = '127.0.0.1'/" "$PG_CONF"
grep -q "^listen_addresses = '127.0.0.1'" "$PG_CONF" \
    || echo "listen_addresses = '127.0.0.1'" | sudo tee -a "$PG_CONF" > /dev/null
sudo sed -i -E "s/^[#[:space:]]*password_encryption[[:space:]]*=.*/password_encryption = scram-sha-256/" "$PG_CONF"

# The application user may connect only from 127.0.0.1, with scram-sha-256.
HBA_LINE="host    ${DB_NAME}    ${DB_USER}    127.0.0.1/32    scram-sha-256"
sudo grep -qF "$HBA_LINE" "$PG_HBA" || echo "$HBA_LINE" | sudo tee -a "$PG_HBA" > /dev/null

sudo systemctl restart postgresql

# Re-set the password so it is stored as a scram-sha-256 verifier.
sudo -u postgres psql -v ON_ERROR_STOP=1 -v usr="$DB_USER" << EOF
\set pw '$(printf '%s' "$DB_PASSWORD" | sed "s/'/''/g")'
ALTER ROLE :"usr" WITH PASSWORD :'pw';
EOF

echo "PostgreSQL setup complete. Listening sockets (expect 127.0.0.1:5432 only):"
sudo ss -tulnp | grep 5432
