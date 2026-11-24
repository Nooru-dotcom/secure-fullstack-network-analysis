#!/usr/bin/env bash
# ufw-setup.sh
# Run according to machine role
set -e

ROLE=$1

if [ "$ROLE" == "vm1" ]; then
    echo "Configuring UFW on VM1 (bscs24056-web)..."
    # Reset
    sudo ufw --force reset
    sudo ufw default deny incoming
    sudo ufw default allow outgoing
    
    # 1. Allow SSH from Admin Host (192.168.56.1)
    sudo ufw allow from 192.168.56.1 to any port 22 proto tcp comment 'SSH from Admin Host'
    
    # 2. Allow HTTPS (443) from everywhere
    sudo ufw allow 443/tcp comment 'HTTPS Client Traffic'
    
    # 3. Allow HTTP (80) for 301 redirection
    sudo ufw allow 80/tcp comment 'HTTP Redirect'
    
    # Enable
    sudo ufw --force enable
    sudo ufw status verbose
    sudo ufw status numbered

elif [ "$ROLE" == "vm2" ]; then
    echo "Configuring UFW on VM2 (bscs24056-api)..."
    # Reset
    sudo ufw --force reset
    sudo ufw default deny incoming
    sudo ufw default allow outgoing
    
    # 1. Allow SSH from Admin Host (192.168.56.1)
    sudo ufw allow from 192.168.56.1 to any port 22 proto tcp comment 'SSH from Admin Host'
    
    # 2. Allow API port (8000) ONLY from VM1 Frontend (192.168.56.10)
    sudo ufw allow from 192.168.56.10 to any port 8000 proto tcp comment 'API traffic from VM1 only'
    
    # 3. Notice: Port 5432 / 3306 has NO UFW RULE!
    # Database is strictly bound to 127.0.0.1 and not accessible across the network.
    
    # Enable
    sudo ufw --force enable
    sudo ufw status verbose
    sudo ufw status numbered
else
    echo "Usage: ./ufw-setup.sh [vm1|vm2]"
    exit 1
fi
