#!/usr/bin/env bash
# generate_certs.sh: self-signed TLS certificate (Appendix B.3).
#
#   sudo ./generate_certs.sh web      # on VM1        -> /etc/ssl/lab/web.{crt,key}
#   ./generate_certs.sh docker        # on Docker VM  -> ./web.{crt,key} (mounted by compose)
#
# The private key (web.key) must never be committed or put in the submission ZIP.
set -euo pipefail

ROLLNO="bscs24056"
XX="56"
ROLE="${1:-}"

case "$ROLE" in
  web)
    CN="${ROLLNO}-web"
    SAN="DNS:${CN},IP:192.168.${XX}.10"
    OUT_DIR="/etc/ssl/lab"
    ;;
  docker)
    CN="${ROLLNO}-docker"
    # localhost is included because Part 5.2 tests https://localhost on the Docker VM
    SAN="DNS:${CN},DNS:localhost,IP:192.168.${XX}.30,IP:127.0.0.1"
    OUT_DIR="$(cd "$(dirname "$0")" && pwd)"
    ;;
  *)
    echo "Usage: $0 [web|docker]" >&2
    exit 1
    ;;
esac

echo "=== Generating certificate for ${CN} in ${OUT_DIR} ==="
mkdir -p "$OUT_DIR"

openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
  -keyout "${OUT_DIR}/web.key" -out "${OUT_DIR}/web.crt" \
  -subj "/CN=${CN}" \
  -addext "subjectAltName=${SAN}"

chmod 600 "${OUT_DIR}/web.key"
chmod 644 "${OUT_DIR}/web.crt"

echo "Certificate verification:"
openssl x509 -in "${OUT_DIR}/web.crt" -noout -subject -issuer -dates -ext subjectAltName

echo "=== Done ==="
