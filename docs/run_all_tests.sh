#!/usr/bin/env bash
# run_all_tests.sh: verification tests for Project 01 (run from the client/admin host).
#
#   VM deployment:      ./run_all_tests.sh
#   Docker deployment:  TARGET_IP=192.168.56.30 API_IP=192.168.56.30 ./run_all_tests.sh
#
# Credentials are read from the environment, never stored in this file:
#   export ADMIN_USER=admin   ADMIN_PASS='<ADMIN_PASSWORD>'
#   export TEST_USER=<user>   TEST_PASS='<USER_PASSWORD>'     (an ordinary "user" account)
# On Windows use Git Bash, or replace curl with curl.exe in PowerShell.

TARGET_IP="${TARGET_IP:-192.168.56.10}"
API_IP="${API_IP:-192.168.56.20}"
BASE="https://${TARGET_IP}"
JAR_ADMIN="$(mktemp)"
JAR_USER="$(mktemp)"
trap 'rm -f "$JAR_ADMIN" "$JAR_USER"' EXIT

code() { curl -sk -o /dev/null -w "%{http_code}" "$@"; }

login_body() { printf '{"username":"%s","password":"%s"}' "$1" "$2"; }

echo "=========================================================="
echo "   Project 01 Network & Security Test Suite -> ${TARGET_IP}"
echo "=========================================================="

echo -e "\n[1] Health check through the reverse proxy (shows which tier answered):"
curl -sk "${BASE}/api/v1/health"; echo

echo -e "\n[2] HTTP (80): 301 redirect on VM1, closed on the Docker VM:"
curl -s -o /dev/null -m 5 -w "HTTP %{http_code} -> %{redirect_url}\n" "http://${TARGET_IP}/" \
  || echo "port 80 not reachable"

echo -e "\n[3] TLS: negotiated version/cipher, and TLS 1.1 must be refused:"
echo | openssl s_client -connect "${TARGET_IP}:443" 2>/dev/null | grep -E "Protocol|Cipher|subject=|issuer="
echo | openssl s_client -connect "${TARGET_IP}:443" -tls1_1 2>&1 | grep -qiE "alert|error|no protocols" \
  && echo "TLS 1.1 refused (expected)" || echo "WARNING: TLS 1.1 was accepted"

echo -e "\n[4] Unauthenticated request (expect 401):"
echo "GET /api/v1/records -> $(code "${BASE}/api/v1/records")"

echo -e "\n[5] Validation error (expect 400) and unknown route (expect 404):"
echo "POST /auth/register bad body -> $(code -X POST "${BASE}/api/v1/auth/register" \
  -H 'Content-Type: application/json' -d '{"username":"x"}')"
echo "GET /api/v1/nope -> $(code "${BASE}/api/v1/nope")"

if [ -n "${ADMIN_PASS:-}" ]; then
  echo -e "\n[6] Admin login: cookie flags (Secure, HttpOnly, SameSite):"
  curl -sk -D - -o /dev/null -c "$JAR_ADMIN" -X POST "${BASE}/api/v1/auth/login" \
    -H 'Content-Type: application/json' \
    -d "$(login_body "${ADMIN_USER:-admin}" "$ADMIN_PASS")" | grep -iE "^HTTP|set-cookie"
  echo "GET /auth/me (admin)             -> $(code -b "$JAR_ADMIN" "${BASE}/api/v1/auth/me")"
  echo "GET /admin/records/raw (admin)   -> $(code -b "$JAR_ADMIN" "${BASE}/api/v1/admin/records/raw") (expect 200)"
else
  echo -e "\n[6] Skipped: set ADMIN_USER / ADMIN_PASS to test the admin login."
fi

if [ -n "${TEST_PASS:-}" ]; then
  echo -e "\n[7] Ordinary user on an admin-only route (expect 403):"
  code -c "$JAR_USER" -X POST "${BASE}/api/v1/auth/login" -H 'Content-Type: application/json' \
    -d "$(login_body "$TEST_USER" "$TEST_PASS")" > /dev/null
  echo "GET /admin/records/raw (user)    -> $(code -b "$JAR_USER" "${BASE}/api/v1/admin/records/raw")"
else
  echo -e "\n[7] Skipped: set TEST_USER / TEST_PASS to test the 403 response."
fi

echo -e "\n[8] Login rate limit (5 r/m, burst 3): expect 401 x4, then 429:"
for i in $(seq 1 10); do
  echo "Attempt $i -> HTTP $(code -X POST "${BASE}/api/v1/auth/login" \
    -H 'Content-Type: application/json' -d '{"username":"attacker","password":"wrongpassword"}')"
done

if command -v nmap > /dev/null; then
  echo -e "\n[9] Port scan of ${TARGET_IP}:"
  nmap -Pn -p 22,80,443,8000,5432 "${TARGET_IP}"
  if [ "${API_IP}" != "${TARGET_IP}" ]; then
    echo -e "\n[10] Port scan of ${API_IP} (8000 and 5432 must not be open from here):"
    nmap -Pn -p 22,80,443,8000,5432 "${API_IP}"
  fi
else
  echo -e "\n[9] nmap not installed, port scans skipped."
fi

echo -e "\n=========================================================="
echo "                 All Tests Completed"
echo "=========================================================="
