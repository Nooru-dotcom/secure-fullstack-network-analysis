#!/usr/bin/env bash
# generate_certs.sh
# Generate self-signed TLS certificates for bscs24056-web (VM1) and bscs24056-docker (VM3)
set -e

ROLLNO="bscs24056"
XX="56"

echo "=== Generating Certificate for VM1: ${ROLLNO}-web (192.168.${XX}.10) ==="
mkdir -p /etc/ssl/lab

openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
  -keyout /etc/ssl/lab/web.key -out /etc/ssl/lab/web.crt \
  -subj "/CN=${ROLLNO}-web" \
  -addext "subjectAltName=DNS:${ROLLNO}-web,DNS:api.lab.local,IP:192.168.${XX}.10"

chmod 600 /etc/ssl/lab/web.key
chmod 644 /etc/ssl/lab/web.crt

echo "Certificate verification:"
openssl x509 -in /etc/ssl/lab/web.crt -noout -subject -issuer -dates -ext subjectAltName

echo "=== Done ==="
