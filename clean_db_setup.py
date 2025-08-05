# ===================================
# clean_database_setup.py - Fresh Database with Enhanced Schema
# ===================================

import sqlite3
import os
from datetime import datetime

def clean_database_setup():
    """Remove old database and create fresh one with enhanced schema"""

    print("Setting up clean bridge monitoring database...")

    # Backup existing database if it exists (just in case)
    if os.path.exists('bridge_transactions.db'):
        backup_name = f'bridge_transactions_old_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
        os.rename('bridge_transactions.db', backup_name)
        print(f" Old database backed up as: {backup_name}")

    try:
        # Create fresh database with enhanced schema
        conn = sqlite3.connect('bridge_transactions.db')
        cursor = conn.cursor()

        print(" Creating enhanced transactions table...")

        # Create table with ALL columns the enhanced monitor needs
        cursor.execute('''
            CREATE TABLE transactions (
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

        # Create indexes for better performance
        cursor.execute('CREATE INDEX idx_status ON transactions(status)')
        cursor.execute('CREATE INDEX idx_bridge_name ON transactions(bridge_name)')
        cursor.execute('CREATE INDEX idx_created_at ON transactions(created_at)')
        cursor.execute('CREATE INDEX idx_direction ON transactions(direction)')

        conn.commit()

        # Verify the schema
        cursor.execute("PRAGMA table_info(transactions)")
        columns = cursor.fetchall()

        print(" Enhanced database created successfully!")
        print(f" Schema has {len(columns)} columns:")
        for col in columns:
            print(f"   - {col[1]} ({col[2]})")

        conn.close()

        # Test the database works with enhanced monitor format
        test_database()

        return True

    except Exception as e:
        print(f" Database setup failed: {e}")
        return False

def test_database():
    """Test that the database works with enhanced monitor format"""
    try:
        conn = sqlite3.connect('bridge_transactions.db')
        cursor = conn.cursor()

        # Test inserting a record with the enhanced schema
        cursor.execute('''
            INSERT INTO transactions
            (tx_hash, direction, bridge_name, from_address, to_address,
             value_wei, gas_price, gas_used, block_number, token_symbol, usd_value)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            '0xtest_enhanced_monitor_compatibility',
            'ETH→BSC',
            'Test Bridge',
            '0x742d35Cc6cF32532532532532532532Cc6cF32532532',
            '0x1234567890123456789012345678901234567890',
            '1000000000000000000',
            '20000000000',
            '21000',
            12345678,
            'ETH',
            '2500.00'
        ))

        # Verify it was inserted
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE tx_hash = ?", ('0xtest_enhanced_monitor_compatibility',))
        count = cursor.fetchone()[0]

        if count == 1:
            print(" Database compatibility test passed!")

            # Clean up test record
            cursor.execute("DELETE FROM transactions WHERE tx_hash = ?", ('0xtest_enhanced_monitor_compatibility',))
            conn.commit()
        else:
            print(" Database compatibility test failed!")
            return False

        conn.close()
        return True

    except Exception as e:
        print(f" Database test failed: {e}")
        return False

def show_database_info():
    """Show database information"""
    try:
        conn = sqlite3.connect('bridge_transactions.db')
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM transactions")
        count = cursor.fetchone()[0]

        cursor.execute("SELECT name FROM sqlite_master WHERE type='index'")
        indexes = cursor.fetchall()

        print(f"\n DATABASE INFO:")
        print(f"    File: bridge_transactions.db")
        print(f"    Transactions: {count}")
        print(f"    Indexes: {len(indexes)} (for performance)")
        print(f"    Ready for enhanced monitor!")

        conn.close()

    except Exception as e:
        print(f" Could not read database info: {e}")

if __name__ == "__main__":
    print(" Clean Bridge Database Setup")
    print("=" * 35)
    print(" This will DELETE existing database and create fresh one")
    print(" Enhanced schema will support all new features")
    print()

    # Show what we're about to do
    if os.path.exists('bridge_transactions.db'):
        try:
            conn = sqlite3.connect('bridge_transactions.db')
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM transactions")
            count = cursor.fetchone()[0]
            conn.close()
            print(f" Current database has {count} transactions (will be backed up)")
        except:
            print(" Found existing database file")
    else:
        print("No existing database found")

    print()

    # Run setup
    if clean_database_setup():
        show_database_info()

        print("\n SUCCESS!")
        print("=" * 25)
        print(" Clean database ready!")
        print(" Now run: python expanded_monitor.py")
        print(" Then run: python enhanced_dashboard.py")
        print(" No more schema errors!")
    else:
        print("\n SETUP FAILED!")
        print(" Check error messages above")