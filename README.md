# 🤖 Codestral CLI

A powerful command-line interface for **Codestral** - Mistral's code generation AI model. Provides both direct CLI access and OpenAI-compatible proxy for universal integration.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Codestral](https://img.shields.io/badge/AI-Codestral-purple.svg)](https://codestral.mistral.ai/)

## 🌟 Features

- 🎯 **Interactive CLI** - GitHub Copilot-like experience for Codestral
- 🌐 **OpenAI Proxy** - Use Codestral with any OpenAI-compatible tool
- 💻 **Coding Tools** - Built-in tools for analysis, review, debugging
- 🎨 **Rich Interface** - Beautiful terminal UI with loading animations
- ⚡ **Fast & Reliable** - Optimized for developer productivity

## 🚀 Quick Start

### 1. Installation
```bash
git clone https://github.com/yourusername/codestral-cli.git
cd codestral-cli
pip install -r requirements.txt
```

### 2. Configure API Key
Get your API key from [Mistral Console](https://console.mistral.ai/) and set it:
```bash
export MISTRAL_API_KEY="your-codestral-api-key"
```

### 3. Usage

#### Direct CLI
```bash
# Interactive mode
python3 main.py

# Single prompt
python3 main.py -p "Write a Python function to sort a list"

# Coding mode with enhanced prompts
python3 main.py -c "Create a REST API with FastAPI"
```

#### OpenAI-Compatible Proxy
```bash
# Start proxy server
python3 proxy/server.py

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
