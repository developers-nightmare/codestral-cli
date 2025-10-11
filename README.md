# 🤖 Codestral AI Integration

A comprehensive suite of tools and integrations to use **Codestral** as an AI provider for coding assistance, compatible with GitHub Copilot CLI workflows.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Codestral](https://img.shields.io/badge/AI-Codestral-purple.svg)](https://codestral.mistral.ai/)

## 🌟 Features

- 🎯 **Direct Codestral CLI** - GitHub Copilot-like interface for Codestral
- 🌐 **OpenAI-Compatible Proxy** - Use Codestral with any OpenAI-compatible tool
- 🔧 **Multiple Integration Methods** - Choose the best approach for your workflow
- 💻 **Enhanced Coding Mode** - Optimized prompts for programming tasks
- 🎨 **Interactive Experience** - Chat-like interface with conversation history
- ⚡ **Production Ready** - Error handling, timeouts, and robust API integration

## 🚀 Quick Start

### 1. Install Dependencies
```bash
# Requires Python 3.11+
pip install requests aiohttp
```

### 2. Configure API Key
Set your Mistral API key in the configuration files or as an environment variable:
```bash
export MISTRAL_API_KEY="your-api-key-here"
```

### 3. Choose Your Interface

#### Option A: Direct CLI (Recommended)
```bash
# Make executable and install
chmod +x cli/main.py
ln -s $(pwd)/cli/main.py /usr/local/bin/codestral-cli

# Use it!
codestral-cli                           # Interactive mode
codestral-cli -p "Write a Python function to sort a list"
codestral-cli -c "Create a REST API in Flask"
```

#### Option B: OpenAI-Compatible Proxy
```bash
# Start the proxy server
python3 proxy/server.py

# Use with any OpenAI-compatible tool
export OPENAI_API_BASE="http://localhost:8080/v1"
```

## 📁 Repository Structure

```
codestral-ai-integration/
├── cli/                    # Direct Codestral CLI
│   └── main.py            # Main CLI application
├── proxy/                 # OpenAI-compatible proxy server
│   ├── server.py         # Async server (recommended)
│   └── simple_server.py  # Simple HTTP server
├── scripts/              # Utility scripts
│   └── start-codestral-services.sh
├── docs/                 # Documentation
│   ├── Codestral_AI_Provider_Integration.md
│   └── Codestral_Integration_Summary.md
├── examples/             # Usage examples
├── tests/               # Test files
└── README.md           # This file
```

## 💡 Usage Examples

### Interactive Coding Session
```bash
codestral-cli
# 👤 You: Write a Python decorator for timing functions
# 🤖 Codestral: Here's a timing decorator...
```

### Single Prompt Mode
```bash
codestral-cli -p "Explain how async/await works in JavaScript"
```

### Enhanced Coding Mode
```bash
codestral-cli -c "Create a microservice with FastAPI and Docker"
```

### Using the Proxy Server
```bash
# Start server
python3 proxy/server.py &

# Test with curl
curl -X POST http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "Hello Codestral!"}]}'
```

## 🔧 Configuration

### API Key Configuration
The tools support multiple ways to configure your Mistral API key:

1. **Environment Variable**: `MISTRAL_API_KEY=your-key`
2. **Direct Configuration**: Edit the API key in the source files
3. **Config File**: Create a `config.json` file (see examples/)

### Model Configuration
- **Default Model**: `codestral-latest`
- **Endpoint**: `https://codestral.mistral.ai/v1`
- **Supported Operations**: Chat completions, code completions, fill-in-the-middle

## 🔀 Integration Options

### With GitHub Copilot CLI
Use the OpenAI proxy to integrate with GitHub Copilot CLI:

```bash
# Start proxy
python3 proxy/server.py &

# Configure Copilot CLI to use local proxy (if supported)
export OPENAI_API_BASE="http://localhost:8080/v1"
```

### With VS Code
Use the proxy server with VS Code extensions that support custom OpenAI endpoints.

### With Other Tools
Any tool that supports OpenAI-compatible APIs can use the proxy server.

## 🛠️ Development

### Running Tests
```bash
python -m pytest tests/
```

### Code Quality
```bash
# Install development dependencies
pip install black flake8 mypy

# Format code
black .

# Lint code
flake8 .

# Type checking
mypy .
```

## 🤝 Contributing

We welcome contributions from all developers! See our [Contributing Guide](CONTRIBUTING.md) for details on how to get involved.

### Ways to Contribute
- 🐛 **Bug Reports** - Found an issue? Let us know!
- ✨ **Feature Requests** - Have ideas for improvements?
- 💻 **Code Contributions** - Submit PRs for fixes and features
- 📚 **Documentation** - Help improve our docs
- 🧪 **Testing** - Add tests and improve coverage
- 🎨 **Examples** - Create usage examples and tutorials

### Development Setup
```bash
# Clone the repository
git clone https://github.com/yourusername/codestral-ai-integration.git
cd codestral-ai-integration

# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest

# Start developing!
```

## 📊 Comparison with GitHub Copilot CLI

| Feature | GitHub Copilot CLI | Codestral CLI | OpenAI Proxy |
|---------|-------------------|---------------|--------------|
| **AI Provider** | GitHub Copilot | Codestral | Codestral |
| **Interactive Mode** | ✅ | ✅ | ✅ (via tools) |
| **Direct Prompts** | ✅ | ✅ | ✅ |
| **Coding Focus** | General | ⭐ Enhanced | Configurable |
| **API Access** | GitHub | Direct Mistral | OpenAI-Compatible |
| **Integration** | Native | Standalone | Universal |

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Mistral AI** for the excellent Codestral model
- **GitHub** for the Copilot CLI inspiration
- **OpenAI** for the API standard that enables easy integration

## 🔗 Links

- [Codestral by Mistral AI](https://codestral.mistral.ai/)
- [GitHub Copilot CLI](https://github.com/github/copilot-cli)
- [OpenAI API Documentation](https://platform.openai.com/docs/api-reference)

---

**Made with ❤️ for the developer community**

*Empowering developers with AI-assisted coding using Codestral*