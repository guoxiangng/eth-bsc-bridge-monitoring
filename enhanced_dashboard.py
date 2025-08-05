# ===================================
# enhanced_dashboard.py - Bridge Performance Analytics
# ===================================

from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse
import sqlite3
from datetime import datetime, timedelta
from typing import Optional
import statistics

app = FastAPI(title="Enhanced Bridge Monitor Dashboard")

@app.get("/")
async def enhanced_dashboard(
    bridge_filter: Optional[str] = Query(None, description="Filter by bridge"),
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    direction_filter: Optional[str] = Query(None, description="Filter by direction"),
    page: int = Query(1, description="Page number"),
    per_page: int = Query(25, description="Items per page")
):
    """Enhanced bridge dashboard with analytics and filtering"""
    try:
        # Get comprehensive stats
        stats = get_comprehensive_stats()
        bridge_performance = get_bridge_performance()
        recent_transactions = get_filtered_transactions(
            bridge_filter, status_filter, direction_filter, page, per_page
        )
        alerts = get_stuck_transactions()
        
        # Calculate pagination info
        total_count = get_transaction_count(bridge_filter, status_filter, direction_filter)
        total_pages = (total_count + per_page - 1) // per_page
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title> ETH-BSC Bridge Performance Monitor</title>
            <meta charset="utf-8">
            <style>
                body {{
                    font-family: 'SF Mono', 'Monaco', 'Inconsolata', 'Roboto Mono', monospace;
                    margin: 0;
                    background: #0d1117;
                    color: #c9d1d9;
                    line-height: 1.6;
                }}
                .container {{ max-width: 1400px; margin: 0 auto; padding: 20px; }}
                .header {{
                    text-align: center;
                    border-bottom: 1px solid #30363d;
                    padding-bottom: 20px;
                    margin-bottom: 30px;
                }}
                .header h1 {{ color: #58a6ff; margin: 0; }}
                .header .subtitle {{ color: #8b949e; margin: 10px 0; }}
                
                /* Performance Cards */
                .performance-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                    gap: 20px;
                    margin-bottom: 30px;
                }}
                .performance-card {{
                    background: #161b22;
                    border: 1px solid #30363d;
                    border-radius: 8px;
                    padding: 20px;
                }}
                .performance-card h3 {{ color: #f0f6fc; margin-top: 0; }}
                .bridge-stat {{
                    display: flex;
                    justify-content: space-between;
                    margin: 8px 0;
                    padding: 8px;
                    background: #0d1117;
                    border-radius: 4px;
                }}
                .bridge-name {{ color: #58a6ff; }}
                .bridge-time {{ color: #7ee787; }}
                .bridge-time.slow {{ color: #f85149; }}
                .bridge-time.medium {{ color: #d29922; }}
                
                /* Quick Stats */
                .stats-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
                    gap: 15px;
                    margin-bottom: 30px;
                }}
                .stat-card {{
                    background: #161b22;
                    border: 1px solid #30363d;
                    border-radius: 6px;
                    padding: 15px;
                    text-align: center;
                }}
                .stat-number {{ font-size: 24px; font-weight: bold; color: #58a6ff; }}
                .stat-label {{ color: #8b949e; font-size: 14px; margin-top: 5px; }}
                
                /* Alerts */
                .alerts {{
                    background: #1c1e24;
                    border: 1px solid #f85149;
                    border-radius: 6px;
                    padding: 15px;
                    margin-bottom: 20px;
                }}
                .alert-item {{
                    display: flex;
                    justify-content: space-between;
                    padding: 8px;
                    margin: 4px 0;
                    background: #0d1117;
                    border-radius: 4px;
                }}
                
                /* Filters */
                .filters {{
                    background: #161b22;
                    border: 1px solid #30363d;
                    border-radius: 6px;
                    padding: 20px;
                    margin-bottom: 20px;
                }}
                .filter-row {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 15px;
                    align-items: end;
                }}
                select, button {{
                    background: #21262d;
                    color: #c9d1d9;
                    border: 1px solid #30363d;
                    border-radius: 4px;
                    padding: 8px 12px;
                    font-family: inherit;
                }}
                button {{ background: #238636; cursor: pointer; }}
                button:hover {{ background: #2ea043; }}
                
                /* Transactions Table */
                .table-container {{
                    background: #161b22;
                    border: 1px solid #30363d;
                    border-radius: 6px;
                    overflow: hidden;
                }}
                table {{ width: 100%; border-collapse: collapse; }}
                th {{
                    background: #21262d;
                    color: #f0f6fc;
                    padding: 12px;
                    text-align: left;
                    font-weight: 600;
                }}
                td {{
                    padding: 10px 12px;
                    border-bottom: 1px solid #30363d;
                }}
                .hash {{ color: #58a6ff; font-family: monospace; }}
                .pending {{ color: #d29922; }}
                .completed {{ color: #7ee787; }}
                .timeout {{ color: #f85149; }}
                .stuck {{ background: #2d1b17 !important; }}
                
                /* Pagination */
                .pagination {{
                    display: flex;
                    justify-content: center;
                    gap: 10px;
                    margin: 20px 0;
                }}
                .pagination a {{
                    color: #58a6ff;
                    text-decoration: none;
                    padding: 8px 12px;
                    border: 1px solid #30363d;
                    border-radius: 4px;
                }}
                .pagination a:hover {{ background: #21262d; }}
                .pagination .active {{ background: #1f6feb; color: white; }}
                
                /* Auto-refresh indicator */
                .refresh-indicator {{
                    position: fixed;
                    top: 15px;
                    right: 15px;
                    background: #238636;
                    color: white;
                    padding: 8px 12px;
                    border-radius: 4px;
                    font-size: 12px;
                }}
            </style>
            <meta http-equiv="refresh" content="30">
        </head>
        <body>
            <div class="container">
                <div class="refresh-indicator">⟳ Auto-refresh: 30s</div>
                
                <div class="header">
                    <h1>🌉 ETH ↔ BSC Bridge Performance Monitor</h1>
                    <div class="subtitle">Real-time cross-chain transaction analytics & bridge comparison</div>
                    <div style="color: #6e7681; font-size: 14px;">
                        Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC
                    </div>
                </div>
                
                {generate_alerts_section(alerts)}
                
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-number">{stats['total']}</div>
                        <div class="stat-label">Total Tracked</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{stats['pending']}</div>
                        <div class="stat-label">Currently Pending</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{stats['completed']}</div>
                        <div class="stat-label">Completed</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{stats['hour']}</div>
                        <div class="stat-label">Last Hour</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{stats['day']}</div>
                        <div class="stat-label">Last 24h</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{stats['avg_completion']:.1f}m</div>
                        <div class="stat-label">Avg Completion</div>
                    </div>
                </div>
                
                <div class="performance-grid">
                    <div class="performance-card">
                        <h3>🏆 Bridge Performance (Last 24h)</h3>
                        {generate_bridge_performance_html(bridge_performance)}
                    </div>
                    
                    <div class="performance-card">
                        <h3>📊 Direction Analysis</h3>
                        <div class="bridge-stat">
                            <span>ETH → BSC</span>
                            <span style="color: #58a6ff;">{stats['eth_to_bsc']} transactions</span>
                        </div>
                        <div class="bridge-stat">
                            <span>BSC → ETH</span>
                            <span style="color: #58a6ff;">{stats['bsc_to_eth']} transactions</span>
                        </div>
                        <div class="bridge-stat">
                            <span>Success Rate</span>
                            <span style="color: #7ee787;">{stats['success_rate']:.1f}%</span>
                        </div>
                    </div>
                </div>
                
                <div class="filters">
                    <h3>🔍 Filter Transactions</h3>
                    <form method="get" class="filter-row">
                        <div>
                            <label>Bridge:</label>
                            
<select name="bridge_filter">
    <option value="">All Bridges</option>
    {"".join([f'<option value="{b}" {"selected" if bridge_filter == b else ""}>{b}</option>' for b in get_all_bridges()])}
</select>

                        </div>
                        <div>
                            <label>Status:</label>
                            <select name="status_filter">
                                <option value="">All Status</option>
                                <option value="pending" {'selected' if status_filter == 'pending' else ''}>Pending</option>
                                <option value="completed" {'selected' if status_filter == 'completed' else ''}>Completed</option>
                                <option value="timeout" {'selected' if status_filter == 'timeout' else ''}>Timeout</option>
                            </select>
                        </div>
                        <div>
                            <label>Direction:</label>
                            <select name="direction_filter">
                                <option value="">All Directions</option>
                                <option value="ETH→BSC" {'selected' if direction_filter == 'ETH→BSC' else ''}>ETH → BSC</option>
                                <option value="BSC→ETH" {'selected' if direction_filter == 'BSC→ETH' else ''}>BSC → ETH</option>
                            </select>
                        </div>
                        <div>
                            <label>Per Page:</label>
                            <select name="per_page">
                                <option value="25" {'selected' if per_page == 25 else ''}>25</option>
                                <option value="50" {'selected' if per_page == 50 else ''}>50</option>
                                <option value="100" {'selected' if per_page == 100 else ''}>100</option>
                            </select>
                        </div>
                        <div>
                            <button type="submit">Apply Filters</button>
                        </div>
                    </form>
                </div>
                
                <div class="table-container">
                    <table>
                        <tr>
                            <th>Transaction Hash</th>
                            <th>Direction</th>
                            <th>Bridge</th>
                            <th>Status</th>
                            <th>Time Elapsed</th>
                            <th>Value</th>
                            <th>Created</th>
                        </tr>
                        {generate_transaction_rows(recent_transactions)}
                    </table>
                </div>
                
                {generate_pagination(page, total_pages, bridge_filter, status_filter, direction_filter, per_page)}
                
                <div style="text-align: center; margin-top: 40px; color: #6e7681; font-size: 14px;">
                    <p>
                        API: <a href="/api/stats" style="color: #58a6ff;">/api/stats</a> | 
                        Health: <a href="/health" style="color: #58a6ff;">/health</a> |
                        Raw Data: <a href="/api/transactions" style="color: #58a6ff;">/api/transactions</a>
                    </p>
                    <p>Showing {len(recent_transactions)} of {total_count} total transactions</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return HTMLResponse(content=html)
        
    except Exception as e:
        return HTMLResponse(content=f"""
        <html><body style="background:#0d1117;color:#f85149;font-family:monospace;padding:40px;">
        <h1>🚨 Dashboard Error</h1>
        <p>{str(e)}</p>
        <p><a href="/health" style="color:#58a6ff;">Check Health Status</a></p>
        </body></html>
        """)

def get_comprehensive_stats():
    """Get comprehensive statistics"""
    try:
        conn = sqlite3.connect('bridge_transactions.db', timeout=10)
        cursor = conn.cursor()
        
        # Basic counts
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE status = 'pending'")
        pending = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE status = 'completed'")
        completed = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM transactions")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE created_at > datetime('now', '-1 hour')")
        hour = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE created_at > datetime('now', '-1 day')")
        day = cursor.fetchone()[0]
        
        # Direction analysis
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE direction = 'ETH→BSC'")
        eth_to_bsc = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE direction LIKE 'BSC→ETH%'")
        bsc_to_eth = cursor.fetchone()[0]
        
        # Average completion time
        cursor.execute("SELECT completion_time FROM transactions WHERE completion_time IS NOT NULL")
        completion_times = [row[0] for row in cursor.fetchall()]
        avg_completion = statistics.mean(completion_times) / 60 if completion_times else 0
        
        # Success rate
        success_rate = (completed / total * 100) if total > 0 else 0
        
        conn.close()
        
        return {
            "pending": pending,
            "completed": completed,
            "total": total,
            "hour": hour,
            "day": day,
            "eth_to_bsc": eth_to_bsc,
            "bsc_to_eth": bsc_to_eth,
            "avg_completion": avg_completion,
            "success_rate": success_rate
        }
        
    except Exception as e:
        print(f"Stats error: {e}")
        return {"pending": 0, "completed": 0, "total": 0, "hour": 0, "day": 0, 
                "eth_to_bsc": 0, "bsc_to_eth": 0, "avg_completion": 0, "success_rate": 0}

def get_bridge_performance():
    """Get bridge performance metrics"""
    try:
        conn = sqlite3.connect('bridge_transactions.db', timeout=10)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT bridge_name,
                   COUNT(*) as total,
                   AVG(completion_time) as avg_time,
                   COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_count
            FROM transactions 
            WHERE created_at > datetime('now', '-1 day')
            AND bridge_name IS NOT NULL
            GROUP BY bridge_name
            ORDER BY total DESC
        ''')
        
        performance = []
        for row in cursor.fetchall():
            bridge_name, total, avg_time, completed_count = row
            success_rate = (completed_count / total * 100) if total > 0 else 0
            avg_minutes = (avg_time / 60) if avg_time else 0
            
            performance.append({
                "name": bridge_name,
                "total": total,
                "avg_time": avg_minutes,
                "success_rate": success_rate,
                "status": "fast" if avg_minutes < 5 else "medium" if avg_minutes < 15 else "slow"
            })
        
        conn.close()
        return performance
        
    except Exception as e:
        print(f"Performance error: {e}")
        return []

def get_stuck_transactions():
    """Get transactions that might be stuck"""
    try:
        conn = sqlite3.connect('bridge_transactions.db', timeout=10)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT tx_hash, bridge_name, direction, created_at
            FROM transactions 
            WHERE status = 'pending' 
            AND created_at < datetime('now', '-30 minutes')
            ORDER BY created_at ASC
            LIMIT 5
        ''')
        
        alerts = []
        for row in cursor.fetchall():
            tx_hash, bridge_name, direction, created_at = row
            created = datetime.strptime(created_at, '%Y-%m-%d %H:%M:%S')
            elapsed = (datetime.now() - created).total_seconds() / 60
            
            alerts.append({
                "tx_hash": tx_hash,
                "bridge_name": bridge_name,
                "direction": direction,
                "elapsed_minutes": elapsed
            })
        
        conn.close()
        return alerts
    except Exception as e:
        print(f"Alerts error: {e}")
        return []

def get_filtered_transactions(bridge_filter, status_filter, direction_filter, page, per_page):
    """Get filtered transactions with pagination"""
    try:
        conn = sqlite3.connect('bridge_transactions.db', timeout=10)
        cursor = conn.cursor()
        
        # Build WHERE clause
        where_conditions = []
        params = []
        
        if bridge_filter:
            where_conditions.append("bridge_name LIKE ?")
            params.append(f"%{bridge_filter}%")
        
        if status_filter:
            where_conditions.append("status = ?")
            params.append(status_filter)
        
        if direction_filter:
            where_conditions.append("direction LIKE ?")
            params.append(f"%{direction_filter}%")
        
        where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""
        
        # Add pagination
        offset = (page - 1) * per_page
        params.extend([per_page, offset])
        
        query = f'''
            SELECT tx_hash, direction, bridge_name, status, created_at, completion_time, value_wei, token_symbol
            FROM transactions 
            {where_clause}
            ORDER BY created_at DESC 
            LIMIT ? OFFSET ?
        '''
        
        cursor.execute(query, params)
        transactions = cursor.fetchall()
        
        conn.close()
        return transactions
        
    except Exception as e:
        print(f"Transactions error: {e}")
        return []

def get_transaction_count(bridge_filter, status_filter, direction_filter):
    """Get total count for pagination"""
    try:
        conn = sqlite3.connect('bridge_transactions.db', timeout=10)
        cursor = conn.cursor()
        
        where_conditions = []
        params = []
        
        if bridge_filter:
            where_conditions.append("bridge_name LIKE ?")
            params.append(f"%{bridge_filter}%")
        
        if status_filter:
            where_conditions.append("status = ?")  
            params.append(status_filter)
        
        if direction_filter:
            where_conditions.append("direction LIKE ?")
            params.append(f"%{direction_filter}%")
        
        where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""
        
        cursor.execute(f"SELECT COUNT(*) FROM transactions {where_clause}", params)
        count = cursor.fetchone()[0]
        
        conn.close()
        return count
    except Exception as e:
        print(f"Count error: {e}")
        return 0


def get_all_bridges():
    conn = sqlite3.connect('bridge_transactions.db')
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT bridge_name FROM transactions WHERE bridge_name IS NOT NULL")
    bridges = [row[0] for row in cursor.fetchall() if row[0]]
    conn.close()
    return sorted(bridges)

def generate_alerts_section(alerts):
    """Generate alerts HTML"""
    if not alerts:
        return ""
    
    alert_html = '<div class="alerts"><h3>🚨 Potentially Stuck Transactions</h3>'
    for alert in alerts:
        alert_html += f'''
        <div class="alert-item">
            <span>
                <strong>{alert["tx_hash"][:16]}...</strong> 
                via {alert["bridge_name"]} ({alert["direction"]})
            </span>
            <span style="color: #f85149;">{alert["elapsed_minutes"]:.0f}m elapsed</span>
        </div>
        '''
    alert_html += '</div>'
    return alert_html

def generate_bridge_performance_html(performance):
    """Generate bridge performance HTML"""
    if not performance:
        return '<div style="color: #6e7681;">No performance data available yet</div>'
    
    html = ""
    for bridge in performance:  # Top 6 bridges
        time_class = bridge["status"]
        html += f'''
        <div class="bridge-stat">
            <span class="bridge-name">{bridge["name"]}</span>
            <span class="bridge-time {time_class}">
                {bridge["avg_time"]:.1f}m avg | {bridge["success_rate"]:.0f}% success
            </span>
        </div>
        '''
    return html

def generate_transaction_rows(transactions):
    """Generate transaction table rows"""
    if not transactions:
        return '<tr><td colspan="7" style="text-align:center;color:#6e7681;">No transactions match current filters</td></tr>'
    
    rows = ""
    for tx in transactions:
        tx_hash, direction, bridge_name, status, created_at, completion_time, value_wei, token_symbol = tx
        
        # Calculate elapsed time
        try:
            created = datetime.strptime(created_at, '%Y-%m-%d %H:%M:%S')
            elapsed = (datetime.now() - created).total_seconds() / 60
        except:
            elapsed = 0
        
        # Format value
        try:
            value_eth = int(value_wei) / 1e18 if value_wei and int(value_wei) > 0 else 0
            value_display = f"{value_eth:.4f} {token_symbol or 'ETH'}" if value_eth > 0 else "Token Transfer"
        except:
            value_display = "N/A"
        
        # Determine if stuck
        is_stuck = status == 'pending' and elapsed > 30
        row_class = 'stuck' if is_stuck else ''
        
        # Status display
        status_icons = {"pending": "⏳", "completed": "✅", "timeout": "❌"}
        status_display = f'{status_icons.get(status, "🔍")} {status}'
        
        # Time display
        if completion_time:
            time_display = f"{completion_time/60:.1f}m"
        else:
            time_display = f"{elapsed:.1f}m elapsed" if status == 'pending' else 'N/A'
        
        rows += f'''
        <tr class="{row_class}">
            <td class="hash">{tx_hash[:20]}...</td>
            <td>{direction}</td>
            <td>{bridge_name or "Unknown"}</td>
            <td class="{status}">{status_display}</td>
            <td>{time_display}</td>
            <td>{value_display}</td>
            <td>{created_at[5:16]}</td>
        </tr>
        '''
    
    return rows

def generate_pagination(page, total_pages, bridge_filter, status_filter, direction_filter, per_page):
    """Generate pagination HTML"""
    if total_pages <= 1:
        return ""
    
    # Build query params
    params = []
    if bridge_filter:
        params.append(f"bridge_filter={bridge_filter}")
    if status_filter:
        params.append(f"status_filter={status_filter}")
    if direction_filter:
        params.append(f"direction_filter={direction_filter}")
    if per_page != 25:
        params.append(f"per_page={per_page}")
    
    query_string = "&" + "&".join(params) if params else ""
    
    pagination_html = '<div class="pagination">'
    
    # Previous page
    if page > 1:
        pagination_html += f'<a href="?page={page-1}{query_string}">← Previous</a>'
    
    # Page numbers (show 5 around current)
    start_page = max(1, page - 2)
    end_page = min(total_pages, page + 2)
    
    for p in range(start_page, end_page + 1):
        if p == page:
            pagination_html += f'<a href="#" class="active">{p}</a>'
        else:
            pagination_html += f'<a href="?page={p}{query_string}">{p}</a>'
    
    # Next page
    if page < total_pages:
        pagination_html += f'<a href="?page={page+1}{query_string}">Next →</a>'
    
    pagination_html += '</div>'
    return pagination_html

@app.get("/api/stats")
def api_stats():
    """API endpoint for statistics"""
    return get_comprehensive_stats()

@app.get("/api/performance")  
def api_performance():
    """API endpoint for bridge performance"""
    return get_bridge_performance()

@app.get("/api/transactions")
def api_transactions(
    bridge_filter: Optional[str] = None,
    status_filter: Optional[str] = None,
    limit: int = 100
):
    """API endpoint for transactions"""
    transactions = get_filtered_transactions(bridge_filter, status_filter, None, 1, limit)
    return {
        "transactions": [
            {
                "tx_hash": tx[0],
                "direction": tx[1], 
                "bridge_name": tx[2],
                "status": tx[3],
                "created_at": tx[4],
                "completion_time": tx[5],
                "value_wei": tx[6],
                "token_symbol": tx[7]
            }
            for tx in transactions
        ]
    }

@app.get("/health")
def health():
    """Health check endpoint"""
    try:
        stats = get_comprehensive_stats()
        return {
            "status": "healthy",
            "database": "connected",
            "total_transactions": stats["total"],
            "pending_transactions": stats["pending"],
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }

if __name__ == "__main__":
    import uvicorn
    print("🌐 Starting Enhanced Bridge Dashboard...")
    print("📊 Dashboard: http://0.0.0.0:8000")
    print("📈 Features: Performance analytics, filtering, pagination, alerts")
    print("🎯 Perfect for comparing bridge performance!")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )