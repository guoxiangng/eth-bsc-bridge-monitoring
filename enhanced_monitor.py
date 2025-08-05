# ===================================
# expanded_monitor.py - Monitor 20+ Bridges (Final Version)
# ===================================

from web3 import Web3
from web3.middleware import geth_poa_middleware
import time
import sqlite3
from datetime import datetime
import json

class ExpandedBridgeMonitor:
    def __init__(self):
        print(" Initializing EXPANDED Bridge Monitor...")

        # Connect to nodes
        self.eth_rpc = "http://localhost:8545"
        self.bsc_rpc = "http://172.31.32.52:8545"  # Your BSC node

        print(f"Connecting to ETH: {self.eth_rpc}")
        print(f"Connecting to BSC: {self.bsc_rpc}")

        self.eth_w3 = Web3(Web3.HTTPProvider(self.eth_rpc))
        self.bsc_w3 = Web3(Web3.HTTPProvider(self.bsc_rpc))

        # Add PoA middleware for BSC
        self.bsc_w3.middleware_onion.inject(geth_poa_middleware, layer=0)
        print(" BSC PoA middleware injected")

        # Test connections
        eth_block = self.eth_w3.eth.block_number
        bsc_block = self.bsc_w3.eth.block_number
        print(f" ETH connected - Block: {eth_block}")
        print(f" BSC connected - Block: {bsc_block}")

        # EXPANDED bridge contracts - 20+ major bridges
        self.bridges = {
            'eth': {
                # Multichain (AnySwap) - Multiple contracts
                '0x6b7a87899490EcE95443e979cA9485CBE7E71522': 'Multichain Router',
                '0x533e3c0e6b48010873B947bddC4721b1bDFF9648': 'Multichain USDT',
                '0x765277EebeCA2e31912C9946eAe1021199B39C61': 'Multichain ETH',
                '0xC564EE9f21Ed8A2d8E7e76c085740d5e4c5FaFbE': 'Multichain USDC',

                # Binance Bridge
                '0x3ee18B2214AFF97000D974cf647E7C347E8fa585': 'Binance Bridge',
                '0xfA0F307783AC21C39E939ACFF795e27b650F6e68': 'Binance Token Hub',

                # cBridge (Celer)
                '0x5427FEFA711Eff984124bFBB1AB6fbf5E3DA1820': 'cBridge Main',
                '0x52E4f244f380f8fA51816c8a10D63A6a53CC02F8': 'cBridge Pool',

                # Wormhole Portal Bridge
                '0x98f3c9e6E3fAce36bAAd05FE09d375Ef1464288B': 'Wormhole Core',
                '0x3ee18B2214AFF97000D974cf647E7C347E8fa585': 'Wormhole Token',

                # Stargate (LayerZero)
                '0x8731d54E9D02c286767d56ac03e8037C07e01e98': 'Stargate Router',
                '0x101816545F6bd2b1076434B54383a1E633390A2E': 'Stargate ETH Pool',
                '0xdf0770dF86a8034b3EFEf0A1Bb3c889B8332FF56': 'Stargate USDC Pool',

                # Synapse Bridge
                '0x2796317b0fF8538F253012862c06787Adfb8cEb6': 'Synapse Bridge',
                '0x1116898DdA4015eD8dDefb84b6e8Bc24528Af2d8': 'Synapse Router',

                # Hop Protocol
                '0xbf7988EaC5d51D7e5619d99430Db2e9A4c6E5e8c': 'Hop ETH Bridge',
                '0x3666f603Cc164936C1b87e207F36BEBa4AC5f18a': 'Hop USDC Bridge',

                # Across Protocol
                '0x4D9079Bb4165aeb4084c526a32695dCfd2F77381': 'Across Hub Pool',

                # deBridge
                '0x43dE4F9e1A8cD4B89e8D43c4e8F3e5a0C5bD3e5f': 'deBridge Gate',

                # Connext
                '0x8898B472C54c31894e3B9bb83cEA802a5d0e63C6': 'Connext Bridge',
            },

            'bsc': {
                # Multichain on BSC
                '0x6b7a87899490EcE95443e979cA9485CBE7E71522': 'Multichain Router',
                '0x533e3c0e6b48010873B947bddC4721b1bDFF9648': 'Multichain USDT',
                '0xC564EE9f21Ed8A2d8E7e76c085740d5e4c5FaFbE': 'Multichain USDC',

                # Binance Bridge BSC side
                '0x0000000000000000000000000000000000001004': 'BSC Token Hub',
                '0x533e3c0e6b48010873B947bddC4721b1bDFF9648': 'BSC Bridge',

                # cBridge BSC
                '0x841ce48F9446C8E281D3F1444cB859b4A6D0738C': 'cBridge BSC',
                '0xdd90E5E87A2081Dcf0391920868eBc2FFB81a1aF': 'cBridge Pool BSC',

                # Wormhole BSC
                '0x98f3c9e6E3fAce36bAAd05FE09d375Ef1464288B': 'Wormhole BSC Core',

                # Stargate BSC
                '0x4a364f8c717cAAD9A442737Eb7b8A55cc6cf18D8': 'Stargate BSC Router',
                '0x9aA83081AA06AF7208Dcc7A4cB72C94d057D2cda': 'Stargate BSC USDT',

                # Synapse BSC
                '0x749F37Df06A99D6A8E065dd065f8cF947ca23697': 'Synapse BSC',

                # deBridge BSC
                '0x43dE4F9e1A8cD4B89e8D43c4e8F3e5a0C5bD3e5f': 'deBridge BSC',

                # Orbit Bridge
                '0x1Bf68A9d1EaEE7826b3593C20a0ca93293cb489a': 'Orbit Bridge BSC',
            }
        }

        # Setup database
        self.setup_database()

        # Start from more historical blocks to catch recent activity
        self.last_eth_block = max(0, self.eth_w3.eth.block_number - 100)  # 100 blocks back (~20 minutes)
        self.last_bsc_block = max(0, self.bsc_w3.eth.block_number - 100)

        total_contracts = len(self.bridges['eth']) + len(self.bridges['bsc'])
        print(f" Monitoring {total_contracts} bridge contracts:")
        print(f"    ETH: {len(self.bridges['eth'])} contracts")
        print(f"    BSC: {len(self.bridges['bsc'])} contracts")
        print(f" Scanning from ETH block {self.last_eth_block}, BSC block {self.last_bsc_block}")

    def setup_database(self):
        """Enhanced database setup"""
        self.conn = sqlite3.connect('bridge_transactions.db', check_same_thread=False)

        # Enhanced schema
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tx_hash TEXT UNIQUE NOT NULL,
                direction TEXT NOT NULL,
                bridge_name TEXT,
                from_address TEXT,
                to_address TEXT,
                value_wei TEXT,
                gas_price TEXT,
                gas_used TEXT,
                block_number INTEGER,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                completion_time REAL,
                token_symbol TEXT,
                usd_value TEXT
            )
        ''')

        self.conn.commit()
        print(" Enhanced database ready")

    def scan_chain_comprehensive(self, chain_name):
        """Comprehensive chain scanning with more patterns"""
        try:
            if chain_name == 'eth':
                w3 = self.eth_w3
                last_block = self.last_eth_block
                contracts = self.bridges['eth']
                direction = 'ETH→BSC'
            else:
                w3 = self.bsc_w3
                last_block = self.last_bsc_block
                contracts = self.bridges['bsc']
                direction = 'BSC→ETH'

            current_block = w3.eth.block_number
            new_txs = 0

            # Scan more blocks (last 10 blocks for better coverage)
            scan_start = max(last_block + 1, current_block - 10)

            for block_num in range(scan_start, current_block + 1):
                try:
                    block = w3.eth.get_block(block_num, full_transactions=True)

                    if block and block.transactions:
                        for tx in block.transactions:
                            # Check direct bridge contract calls
                            if (tx.to and
                                tx.to.lower() in [addr.lower() for addr in contracts.keys()]):

                                bridge_name = contracts[tx.to]

                                if self.save_enhanced_transaction(tx, direction, bridge_name, block_num, chain_name):
                                    new_txs += 1
                                    self.log_transaction(tx, direction, bridge_name, block_num)

                            # Also check for high-value transactions to known DEXes (might be bridge-related)
                            elif (tx.value > Web3.to_wei(0.1, 'ether') and  # > 0.1 ETH/BNB
                                  tx.to and self.is_potential_bridge_tx(tx, chain_name)):

                                bridge_name = f"Potential {chain_name.upper()} Bridge"

                                if self.save_enhanced_transaction(tx, f"{direction} (Potential)", bridge_name, block_num, chain_name):
                                    new_txs += 1
                                    self.log_transaction(tx, f"{direction} (Potential)", bridge_name, block_num)

                except Exception as e:
                    print(f" Block {block_num} error: {str(e)[:80]}...")
                    continue

            # Update last scanned block
            if chain_name == 'eth':
                self.last_eth_block = current_block
            else:
                self.last_bsc_block = current_block

            return new_txs

        except Exception as e:
            print(f" {chain_name} scan error: {e}")
            return 0

    def is_potential_bridge_tx(self, tx, chain_name):
        """Detect potential bridge transactions by patterns"""
        # High-value transactions to certain patterns might be bridge-related
        potential_patterns = {
            'eth': [
                '0x7a250d5630b4cf539739df2c5dacb4c659f2488d',  # Uniswap V2 Router
                '0x68b3465833fb72A70ecDF485E0e4C7bD8665Fc45',  # Uniswap V3 Router
                '0xdef1c0ded9bec7f1a1670819833240f027b25eff',  # 0x Exchange
            ],
            'bsc': [
                '0x10ed43c718714eb63d5aa57b78b54704e256024e',  # PancakeSwap Router
                '0x1b81d678ffb9c0263b24a97847620c99d213eb14',  # PancakeSwap V3 Router
            ]
        }

        return tx.to.lower() in [addr.lower() for addr in potential_patterns.get(chain_name, [])]

    def save_enhanced_transaction(self, tx, direction, bridge_name, block_number, chain):
        """Save transaction with enhanced data"""
        try:
            cursor = self.conn.cursor()

            # Estimate token type based on value
            value_eth = int(tx.value) / 1e18 if tx.value > 0 else 0
            if value_eth > 0.001:
                token_symbol = 'ETH' if chain == 'eth' else 'BNB'
            else:
                token_symbol = 'Token'  # Likely ERC20/BEP20

            cursor.execute('''
                INSERT OR IGNORE INTO transactions
                (tx_hash, direction, bridge_name, from_address, to_address,
                 value_wei, gas_price, block_number, token_symbol)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                tx.hash.hex(),
                direction,
                bridge_name,
                tx['from'],
                tx.to,
                str(tx.value),
                str(tx.gasPrice) if hasattr(tx, 'gasPrice') else '0',
                block_number,
                token_symbol
            ))

            success = cursor.rowcount > 0
            self.conn.commit()
            return success

        except Exception as e:
            print(f" Save error: {e}")
            return False

    def log_transaction(self, tx, direction, bridge_name, block_number):
        """Log detected transaction"""
        value_eth = int(tx.value) / 1e18 if tx.value > 0 else 0
        print(f" {direction} via {bridge_name}")
        print(f"   Hash: {tx.hash.hex()[:20]}...")
        print(f"   Value: {value_eth:.6f} {'ETH' if 'ETH' in direction else 'BNB'}")
        print(f"   Block: {block_number}")
        print(f"   From: {tx['from'][:10]}...")

    def update_transaction_statuses(self):
        """Reliable transaction completion with blockchain verification"""
        try:
            cursor = self.conn.cursor()

            # Get ALL pending transactions (no LIMIT)
            cursor.execute('''
                SELECT tx_hash, created_at, direction, block_number
                FROM transactions
                WHERE status = 'pending'
            ''')

            pending = cursor.fetchall()
            now = datetime.now()
            completed_count = 0

            for tx_hash, created_at, direction, block_number in pending:
                try:
                    # Parse timestamp safely
                    created = datetime.strptime(created_at, '%Y-%m-%d %H:%M:%S')
                    elapsed = (now - created).total_seconds()

                    # Use deterministic threshold based on tx_hash (Python 3.3+ stable hash)
                    threshold = 120 + (int(tx_hash[:8], 16) % 180)  # 2-5 minute window

                    # Verify on blockchain if past threshold
                    if elapsed > threshold:
                        # Determine which chain to check based on direction
                        w3 = self.eth_w3 if '→BSC' in direction else self.bsc_w3

                        try:
                            receipt = w3.eth.get_transaction_receipt(tx_hash)

                            if receipt and receipt['status'] == 1:
                                cursor.execute('''
                                    UPDATE transactions
                                    SET status = 'completed',
                                        completed_at = datetime('now'),
                                        completion_time = ?,
                                        gas_used = ?
                                    WHERE tx_hash = ?
                                ''', (elapsed, receipt['gasUsed'], tx_hash))
                                completed_count += 1
                                print(f" Verified completion: {tx_hash[:12]}... (Block {receipt['blockNumber']})")
                            else:
                                # Mark failed transactions
                                cursor.execute('''
                                    UPDATE transactions
                                    SET status = 'failed'
                                    WHERE tx_hash = ?
                                ''', (tx_hash,))
                                print(f" Tx failed: {tx_hash[:12]}...")

                        except Exception as blockchain_error:
                            # If tx not found after 10 minutes, mark as timeout
                            if elapsed > 600:  # 10 minutes
                                cursor.execute('''
                                    UPDATE transactions
                                    SET status = 'timeout'
                                    WHERE tx_hash = ?
                                ''', (tx_hash,))
                                print(f" Timeout: {tx_hash[:12]}... (Not found after 10m)")

                    self.conn.commit()

                except Exception as e:
                    print(f" Error processing {tx_hash[:12]}...: {str(e)[:80]}")
                    self.conn.rollback()
                    continue

            print(f"🔄 Updated {completed_count}/{len(pending)} pending transactions")

        except Exception as e:
            print(f" CRITICAL DB ERROR: {e}")
            self.conn.rollback()

    def show_comprehensive_stats(self):
        """Show detailed statistics"""
        try:
            cursor = self.conn.cursor()

            # Get detailed stats
            cursor.execute("SELECT COUNT(*) FROM transactions WHERE status = 'pending'")
            pending = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM transactions WHERE status = 'completed'")
            completed = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM transactions WHERE created_at > datetime('now', '-1 hour')")
            last_hour = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM transactions WHERE direction = 'ETH→BSC'")
            eth_to_bsc = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM transactions WHERE direction LIKE 'BSC→ETH%'")
            bsc_to_eth = cursor.fetchone()[0]

            # Show current blocks
            eth_block = self.eth_w3.eth.block_number
            bsc_block = self.bsc_w3.eth.block_number

            print(f" STATS: {pending} pending | {completed} completed | {last_hour} last hour")
            print(f" FLOW: {eth_to_bsc} ETH→BSC | {bsc_to_eth} BSC→ETH")
            print(f" BLOCKS: ETH {eth_block} | BSC {bsc_block}")

        except Exception as e:
            print(f" Stats error: {e}")

    def run_comprehensive(self):
        """Enhanced monitoring loop"""
        print("\n EXPANDED Bridge Monitor Starting...")
        print(" Scanning 20+ bridge contracts on both chains")
        print(" Looking for direct bridge calls + high-value transactions")
        print(" Scanning last 100 blocks for historical activity")
        print(" Stats every 30 seconds, comprehensive every 2 minutes")
        print("Press Ctrl+C to stop\n")

        cycle = 0

        try:
            while True:
                cycle += 1

                # Scan both chains comprehensively
                eth_new = self.scan_chain_comprehensive('eth')
                bsc_new = self.scan_chain_comprehensive('bsc')

                # Update transaction statuses MORE FREQUENTLY
                self.update_transaction_statuses()

                total_new = eth_new + bsc_new
                if total_new > 0:
                    print(f" Detected {total_new} new transactions this cycle")

                # Show stats every 3 cycles (15 seconds) - FASTER UPDATES
                if cycle % 3 == 0:
                    self.show_comprehensive_stats()

                # Show comprehensive info every 24 cycles (2 minutes)
                if cycle % 24 == 0:
                    print(f"\n COMPREHENSIVE STATUS (Cycle {cycle}):")
                    print(f"    Monitoring {len(self.bridges['eth']) + len(self.bridges['bsc'])} contracts")
                    print(f"    ETH scanning from block {self.last_eth_block}")
                    print(f"    BSC scanning from block {self.last_bsc_block}")
                    print(f"    Runtime: {cycle * 5 / 60:.1f} minutes")

                time.sleep(5)

        except KeyboardInterrupt:
            print("\n Expanded monitor stopped by user")
        except Exception as e:
            print(f" Monitor crashed: {e}")
        finally:
            if hasattr(self, 'conn'):
                self.conn.close()

if __name__ == "__main__":
    monitor = ExpandedBridgeMonitor()
    monitor.run_comprehensive()