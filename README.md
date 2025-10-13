# 🤖 Codestral CLI

A GitHub Copilot-style terminal interface for **Codestral** - Mistral's code generation AI. Real-time streaming responses with beautiful terminal UI.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Codestral](https://img.shields.io/badge/AI-Codestral-purple.svg)](https://codestral.mistral.ai/)

## ✨ Features

- 💬 **Interactive Chat** - GitHub Copilot-like terminal experience  
- ⚡ **Real-time Streaming** - See responses as they generate
- 🎨 **Rich Terminal UI** - Beautiful formatting and live updates
- 🛠️ **Developer Tools** - Built-in commands for code review, debugging
- 🚀 **Fast & Modern** - Async architecture for responsive UX

## 🚀 Quick Start

### Installation
```bash
git clone https://github.com/yourusername/codestral-cli.git
cd codestral-cli
pip install -r requirements.txt
```

### Setup
```bash
export MISTRAL_API_KEY="your-api-key"
```

### Usage
```bash
# Interactive mode
codestral-cli

# Single prompt  
codestral-cli "Write a Python function to sort a list"

# With token limit
codestral-cli "Explain async Python" --max-tokens 500
```

## 💻 Interactive Commands

Once in interactive mode, use these commands:

```bash
# Basic commands
help          # Show help
clear         # Clear conversation  
exit          # Quit

# Developer tools  
/explain ls -la       # Explain shell commands
/review myfile.py     # Code review
/commit               # Generate commit message
/debug "error msg"    # Debug help
```

## ⚙️ Configuration

Set your API key:
```bash
export MISTRAL_API_KEY="your-key-here"
```

Optional environment variables:
```bash
export MISTRAL_MODEL="codestral-latest"     # Default model
export MISTRAL_BASE_URL="https://..."       # Custom endpoint
```

### 🔒 SSL Certificate Issues

If you encounter SSL certificate errors:

```bash
# Quick fix
python3 fix_ssl.py

# Manual fixes
pip3 install --upgrade certifi
export PYTHONHTTPSVERIFY=0  # Temporary bypass (not recommended)

# macOS specific
/Applications/Python\ 3.x/Install\ Certificates.command
```

## 🎯 Examples

### Code Generation
```bash
$ codestral-cli "Create a FastAPI hello world app"

🤖 Codestral: Here's a simple FastAPI application:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}
```

### Interactive Session
```bash
$ codestral-cli

🚀 Codestral CLI  
Type your message and press Enter. Use 'help' for commands.

👤 You: How do I handle errors in Python?

🤖 Codestral: [streaming response...]
```

## 📝 License

MIT License - see [LICENSE](LICENSE) for details.

# Use with any OpenAI-compatible tool
export OPENAI_API_BASE="http://localhost:8080/v1"
```

## 🛠️ Built-in Tools

The CLI includes powerful developer tools accessible via `/command`:

- `/explain <command>` - Explain shell commands
- `/suggest <task>` - Suggest commands for tasks  
- `/review <file>` - Code review and feedback
- `/analyze <file>` - Analyze code structure
- `/commit` - Generate git commit messages
- `/debug <error>` - Help debug errors
- `/test <file>` - Generate unit tests
- `/docs <code>` - Generate documentation

## 📁 Project Structure

```
codestral-cli/
├── main.py                    # CLI entry point
├── codestral_cli/            # Main package
│   ├── core/                 # Core functionality
│   │   ├── client.py        # API client
│   │   ├── config.py        # Configuration
│   │   └── cli.py           # CLI interface
│   ├── tools/               # Developer tools
│   ├── ui/                  # User interface
│   └── utils/               # Utilities
├── proxy/                   # OpenAI-compatible proxy
│   ├── server.py           # Async server
│   └── simple_server.py    # Simple HTTP server
├── examples/               # Usage examples
└── tests/                  # Test suite
```

## ⚙️ Configuration

### Environment Variables
- `MISTRAL_API_KEY` - Your Codestral API key (required)
- `MISTRAL_MODEL` - Model to use (default: codestral-latest)
- `MISTRAL_BASE_URL` - API base URL (default: https://codestral.mistral.ai/v1)

### Config File
Create `~/.codestral/config.json`:
```json
{
  "model": "codestral-latest",
  "max_tokens": 2000,
  "temperature": 0.1,
  "show_loader": true
}
```

## 🔗 Integration Examples

### With VS Code
```bash
# Start proxy
python3 proxy/server.py &

# Configure VS Code to use local endpoint
# Settings → OpenAI: Base URL → http://localhost:8080/v1
```

### With curl
```bash
curl -X POST http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "Write a Python hello world"}]}'
```

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📝 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- **Mistral AI** for the excellent Codestral model
- **OpenAI** for the API standard enabling easy integration
- The open-source community for inspiration and tools

---

**Built for developers, by developers** ❤️
