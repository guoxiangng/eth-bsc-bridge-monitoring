#!/bin/bash
echo "Setting up ETH-BSC Bridge Monitor..."
mkdir -p bridge-monitor/{src,logs,static}
cd bridge-monitor

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install web3==6.11.3 fastapi==0.104.1 uvicorn==0.24.0 sqlalchemy==2.0.23 python-dotenv==1.0.0 requests==2.31.0

echo "Dependencies installed"

# Create .env file
cat > .env << 'EOF'
# Node endpoints (CHANGE THESE TO YOUR ACTUAL IPs)
ETH_RPC_URL=http://localhost:8545
BSC_RPC_URL=http://bsc-node-ip:8545 

# Monitoring settings
CHECK_INTERVAL=5
ALERT_TIMEOUT=1800
DEBUG=true
EOF

echo "Created .env file - EDIT IT WITH YOUR NODE IPs!"
cd src
echo "create dashboard.py and monitor.py"