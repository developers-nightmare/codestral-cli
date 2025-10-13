# 🔧 Troubleshooting Guide

Solutions for common issues with Codestral CLI.

## 🔒 SSL Certificate Issues

### Problem: Certificate Verification Failed
```
Network error: Cannot connect to host codestral.mistral.ai:443 ssl:True [SSLCertVerificationError: (1, '[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate')]
```

### Solutions:

#### 1. Automatic Fix (Recommended)
```bash
python3 fix_ssl.py
```

#### 2. Manual Certificate Update
```bash
pip3 install --upgrade certifi
```

#### 3. macOS Specific Fix
```bash
/Applications/Python\ 3.x/Install\ Certificates.command
```

#### 4. Temporary Bypass (Development Only)
```bash
PYTHONHTTPSVERIFY=0 codestral-cli "test prompt"
```

## 🔑 API Key Issues

### Problem: Authentication Failed
```
❌ Authentication: Invalid API key. Please check your MISTRAL_API_KEY.
```

### Solutions:

#### 1. Check Environment Variable
```bash
echo $MISTRAL_API_KEY
# Should output your API key
```

#### 2. Set API Key
```bash
export MISTRAL_API_KEY="your-actual-api-key"
```

#### 3. Create Config File
```bash
mkdir -p ~/.codestral
echo '{"api_key": "your-api-key"}' > ~/.codestral/config.json
```

#### 4. Get New API Key
Visit [Mistral Console](https://console.mistral.ai/) to generate a new key.

## 🚫 Exit/Quit Issues

### Problem: Can't Exit Interactive Mode
If `exit`, `quit`, or `Ctrl+C` don't work properly:

### Solutions:

#### 1. Multiple Exit Commands
```bash
exit
quit  
bye
q
```

#### 2. Force Exit
```bash
Ctrl+C (twice if needed)
Ctrl+D (EOF signal)
```

#### 3. Terminal Force Quit
```bash
Ctrl+Z (suspend)
kill %1 (kill suspended job)
```

## 📦 Installation Issues

### Problem: Permission Denied
```bash
bash: ./install.sh: Permission denied
```

### Solution:
```bash
chmod +x install.sh
./install.sh
```

### Problem: Python Module Not Found
```bash
ModuleNotFoundError: No module named 'aiohttp'
```

### Solutions:

#### 1. Install Dependencies
```bash
pip3 install -r requirements.txt
```

#### 2. Use Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### 3. Update pip
```bash
pip3 install --upgrade pip
pip3 install -r requirements.txt
```

## 🌐 Network Issues

### Problem: Connection Timeout
```bash
❌ Network issue: Request timed out. Please try again.
```

### Solutions:

#### 1. Check Internet Connection
```bash
ping google.com
```

#### 2. Check API Status
Visit [Mistral Status Page](https://status.mistral.ai/) or try:
```bash
curl -I https://codestral.mistral.ai/
```

#### 3. Proxy/Firewall Issues
```bash
# If behind corporate firewall, configure proxy
export HTTP_PROXY=http://your-proxy:port
export HTTPS_PROXY=https://your-proxy:port
```

## 🐛 Runtime Issues

### Problem: Streaming Stops Mid-Response
The AI response cuts off unexpectedly.

### Solutions:

#### 1. Increase Token Limit
```bash
codestral-cli "your prompt" --max-tokens 2000
```

#### 2. Check Rate Limits
Wait a moment and try again if you're hitting rate limits.

#### 3. Restart CLI
Exit and restart if the session seems stuck.

### Problem: Rich UI Not Working
Plain text output instead of rich formatting.

### Solutions:

#### 1. Install Rich
```bash
pip3 install rich
```

#### 2. Check Terminal Compatibility
Some terminals don't support rich formatting. Try a different terminal.

#### 3. Force Simple Mode
The CLI automatically falls back to simple text if rich isn't available.

## 🔄 Conversation Issues

### Problem: AI Gives Irrelevant Responses
AI seems to be responding to old conversations.

### Solutions:

#### 1. Clear Conversation
```bash
clear  # In interactive mode
```

#### 2. Restart CLI
```bash
exit
codestral-cli  # Start fresh
```

#### 3. Remove History Files
```bash
rm -rf ~/.codestral/conversation_history.json
```

### Problem: Tools Not Working
Commands like `/explain`, `/review` don't work.

### Solutions:

#### 1. Check Command Syntax
```bash
/explain ls -la  # Correct
explain ls -la   # Wrong - missing /
```

#### 2. View Available Tools
```bash
help  # Shows all available commands and tools
```

## 🖥️ Platform-Specific Issues

### macOS Issues

#### Python Certificate Problems
```bash
# Run Python's certificate installer
/Applications/Python\ 3.x/Install\ Certificates.command

# Or manually update
pip3 install --upgrade certifi
```

#### Permission Issues
```bash
# Fix permissions
chmod +x main.py install.sh fix_ssl.py
```

### Windows Issues

#### PowerShell Execution Policy
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Path Issues
Use full paths or add to PATH:
```cmd
python main.py "your prompt"
```

### Linux Issues

#### Missing Dependencies
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3-pip

# CentOS/RHEL
sudo yum install python3-pip
```

## 📊 Debug Information

### Get Debug Info
```bash
# Version information
codestral-cli --version

# Configuration
codestral-cli
config  # In interactive mode

# Python environment
python3 --version
pip3 list | grep -E "(aiohttp|rich|certifi)"

# SSL certificate info
python3 -c "import ssl, certifi; print(certifi.where())"
```

### Test Connection
```bash
# Test API connectivity  
python3 fix_ssl.py

# Test with bypass
PYTHONHTTPSVERIFY=0 codestral-cli --version
```

## 🆘 Getting Help

If you're still having issues:

1. **Check the logs** - Look for error messages in the terminal output
2. **Search existing issues** - Visit [GitHub Issues](https://github.com/momominds/codestral-cli/issues)
3. **Create a new issue** - Include:
   - Your operating system
   - Python version (`python3 --version`)
   - Complete error message
   - Steps to reproduce
4. **Join the community** - Check for community support channels

## 🛠️ Emergency Fixes

### Nuclear Option: Fresh Install
If everything breaks:

```bash
# Remove everything
rm -rf codestral-cli
rm -rf ~/.codestral

# Fresh install
git clone https://github.com/momominds/codestral-cli.git
cd codestral-cli
./install.sh

# Reconfigure
export MISTRAL_API_KEY="your-key"
```

### Reset Configuration
```bash
# Remove config files
rm -rf ~/.codestral

# Remove conversation history
rm -rf ~/.codestral/conversation_history.json
```

### Check System Requirements
- **Python**: 3.8+ required
- **Internet**: Stable connection needed
- **Storage**: ~50MB for installation
- **RAM**: ~100MB during operation

## 💡 Prevention Tips

1. **Keep dependencies updated**:
   ```bash
   pip3 install --upgrade -r requirements.txt
   ```

2. **Regular certificate updates**:
   ```bash
   pip3 install --upgrade certifi
   ```

3. **Monitor API usage** at [Mistral Console](https://console.mistral.ai/)

4. **Backup your configuration** before making changes

5. **Use version control** for your custom configurations