#!/bin/bash

echo "🚀 Starting ETH-BSC Bridge Monitoring System"
echo "============================================="

echo "📡 Starting enhanced bridge monitor (data collection)..."
python enhanced_monitor.py &
MONITOR_PID=$!

# Wait for monitor to initialize
sleep 3

echo "🌐 Starting dashboard (web interface)..."
python enhanced_dashboard.py &
DASHBOARD_PID=$!

# Wait for dashboard to start
sleep 2

echo ""
echo "✅ BRIDGE MONITORING SYSTEM ACTIVE!"
echo "===================================="
echo "📊 Dashboard: http://localhost:8000"
echo "🌐 External: http://$(curl -s ifconfig.me):8000"
echo ""
echo "🔍 MONITOR STATUS:"
echo "   📡 Enhanced monitor PID: $MONITOR_PID"
echo "   📊 Dashboard PID: $DASHBOARD_PID"
echo "   🗃️ Database: bridge_transactions.db"
echo ""
echo "📈 FEATURES:"
echo "   ✅ 20+ bridge contracts monitored"
echo "   ✅ Real-time transaction detection"
echo "   ✅ Auto-refresh dashboard every 20s"
echo "   ✅ No more BSC PoA errors"
echo ""
echo "🛑 TO STOP: Press Ctrl+C or run:"
echo "   kill $MONITOR_PID $DASHBOARD_PID"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down bridge monitoring system..."
    kill $MONITOR_PID 2>/dev/null
    kill $DASHBOARD_PID 2>/dev/null
    echo "👋 Bridge monitor stopped"
    exit 0
}

# Trap Ctrl+C
trap cleanup SIGINT

# Keep script running and show periodic status
while true; do
    sleep 30
    echo "💓 System running... Monitor PID: $MONITOR_PID | Dashboard PID: $DASHBOARD_PID"
done