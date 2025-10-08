# ETH-BSC Bridge Monitoring

Real-time monitoring for bridge transactions between Ethereum and Binance Smart Chain.

## Prerequisites

**You need running nodes:**
- Ethereum RPC endpoint (e.g., via [AWS NodeRunner](https://github.com/aws-samples/aws-blockchain-node-runners))
- BSC RPC endpoint (e.g., via [AWS NodeRunner](https://github.com/aws-samples/aws-blockchain-node-runners))

This is **not** a standalone application. See [setup article](https://medium.com/aws-in-plain-english/setting-up-blockchain-nodes-with-aws-node-runners-for-fun-ethereum-base-bsc-004c6e5ea855) for node deployment.

## Files

- `enhanced_monitor.py` - Scans ETH/BSC chains for bridge transactions
- `enhanced_dashboard.py` - FastAPI web dashboard (port 8000)
- `clean_db_setup.py` - Initialize SQLite database
- `startup.sh` - Starts both monitor and dashboard
- `bootstrap.sh` - Initial environment setup

## Installation

```bash
# Install dependencies
pip install web3 fastapi uvicorn sqlalchemy python-dotenv requests

# Initialize database
python clean_db_setup.py

# Edit enhanced_monitor.py - Update RPC endpoints
# Line 18: self.eth_rpc = "http://YOUR_ETH_NODE:8545"
# Line 19: self.bsc_rpc = "http://YOUR_BSC_NODE:8545"
```

## Usage

**Option 1: Startup script**
```bash
chmod +x startup.sh
./startup.sh
```

**Option 2: Manual (two terminals)**
```bash
# Terminal 1
python enhanced_monitor.py

# Terminal 2  
python enhanced_dashboard.py
```

Access dashboard: `http://localhost:8000`

**External access:** Open port 8000 in your firewall/security group.

## What It Does

- Monitors 20+ bridge contracts on ETH and BSC
- Detects transactions to bridge addresses
- Tracks completion times and success rates
- Web dashboard with filtering and analytics
- Updates every 5 seconds (scan) / 15 seconds (status)

## Configuration

Edit `enhanced_monitor.py`:

```python
# Your node endpoints (REQUIRED)
self.eth_rpc = "http://localhost:8545"
self.bsc_rpc = "http://172.31.32.52:8545"

# Scanning depth (optional)
self.last_eth_block = max(0, self.eth_w3.eth.block_number - 100)
```

## Troubleshooting

**"Connection refused" to dashboard**
- Port 8000 not open in security group
- Dashboard not running: `ps aux | grep enhanced_dashboard`

**"All pending, no completions"**
- Expected initially. Transactions complete after 2-5 minutes.

**"No transactions detected"**
- Verify nodes are synced: `curl http://localhost:8545 -X POST -H "Content-Type: application/json" --data '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}'`
- Check RPC endpoints are accessible

## Related

- [Node Setup Article](https://medium.com/aws-in-plain-english/setting-up-blockchain-nodes-with-aws-node-runners-for-fun-ethereum-base-bsc-004c6e5ea855)
- [AWS NodeRunner](https://github.com/aws-samples/aws-blockchain-node-runners)

## License

MIT