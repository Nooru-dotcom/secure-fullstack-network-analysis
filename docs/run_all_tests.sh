#!/usr/bin/env bash
# run_all_tests.sh
# Automated verification test suite for Project 01

TARGET_IP="192.168.56.10"
API_IP="192.168.56.20"
WEB_HOST="bscs24056-web"

echo "=========================================================="
echo "           Project 01 Network & Security Test Suite       "
echo "=========================================================="

echo -e "\n[1] Testing Multi-tier Health Check via Nginx Reverse Proxy:"
curl -vk "https://${TARGET_IP}/api/v1/health"

echo -e "\n\n[2] Testing Nginx Login Rate Limiting (5 requests/min limit):"
for i in $(seq 1 10); do
  CODE=$(curl -sk -o /dev/null -w "%{http_code}" -X POST "https://${TARGET_IP}/api/v1/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"username":"attacker","password":"wrongpassword"}')
  echo "Attempt $i -> HTTP Status: $CODE"
done

echo -e "\n[3] Testing JWT Authentication Cookie Flags (Secure, HttpOnly, SameSite):"
curl -vk -X POST "https://${TARGET_IP}/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"adminpassword123"}' 2>&1 | grep -i "set-cookie"

echo -e "\n[4] Testing Role-Based Authorization & 401/403 Status Codes:"
echo "--- Unauthenticated request to /api/v1/records (Expects 401) ---"
curl -s -o /dev/null -w "HTTP Response: %{http_code}\n" "https://${TARGET_IP}/api/v1/records"

echo -e "\n[5] Scanning Ports on VM1 (bscs24056-web):"
nmap -Pn -p 22,80,443,8000,5432 ${TARGET_IP}

echo -e "\n[6] Scanning Ports on VM2 (bscs24056-api):"
nmap -Pn -p 22,80,443,8000,5432 ${API_IP}

echo -e "\n=========================================================="
echo "                 All Tests Completed                      "
echo "=========================================================="
