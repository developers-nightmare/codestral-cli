#!/bin/bash
"""
Start Codestral Services
Convenience script to start the proxy server and show usage information
"""

echo "🚀 Starting Codestral Services"
echo "═══════════════════════════════"
echo

# Check if proxy is already running
if curl -s http://localhost:8080/v1/models > /dev/null 2>&1; then
    echo "✅ Codestral proxy server is already running on port 8080"
else
    echo "🌐 Starting Codestral proxy server..."
    python3 ~/codestral-proxy/simple_server.py &
    PROXY_PID=$!
    sleep 2
    
    if curl -s http://localhost:8080/v1/models > /dev/null 2>&1; then
        echo "✅ Proxy server started successfully (PID: $PROXY_PID)"
    else
        echo "❌ Failed to start proxy server"
        exit 1
    fi
fi

echo
echo "🎯 Available Codestral Interfaces:"
echo "─────────────────────────────────────"
echo "1. 🎨 Codestral CLI (Recommended):"
echo "   codestral-cli                    # Interactive mode"
echo "   codestral-cli -p 'your prompt'  # Single prompt"
echo "   codestral-cli -c 'coding task'  # Enhanced coding mode"
echo
echo "2. 🌐 OpenAI Proxy (for integrations):"
echo "   http://localhost:8080/v1/chat/completions"
echo "   http://localhost:8080/v1/models"
echo
echo "3. 🔧 GitHub Copilot CLI (with MCP tools):"
echo "   copilot                          # Includes Codestral MCP tools"
echo
echo "🔑 API Key: Configured via environment or config file"
echo "🤖 Model: codestral-latest"
echo "📡 Provider: Mistral AI"
echo
echo "💡 Quick test:"
echo "   codestral-cli -p 'Write a Python function to calculate factorial'"
echo
echo "🛑 To stop proxy: pkill -f simple_server.py"