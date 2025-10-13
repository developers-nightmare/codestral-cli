# 🤖 Codestral CLI

A modern GitHub Copilot-style terminal interface for **Codestral** - Mistral's code generation AI. Real-time streaming responses with beautiful terminal UI and powerful developer tools.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Codestral](https://img.shields.io/badge/AI-Codestral-purple.svg)](https://codestral.mistral.ai/)

## ✨ Features

- 💬 **Interactive Chat** - GitHub Copilot-like terminal experience  
- ⚡ **Real-time Streaming** - See responses as they generate, token by token
- 🎨 **Rich Terminal UI** - Beautiful formatting with live updates and markdown support
- 🛠️ **Developer Tools** - Built-in commands for code review, debugging, explanations
- 🚀 **Async Architecture** - Non-blocking, responsive interface
- 🔧 **Easy Setup** - One-command installation with automatic SSL handling

## 🚀 Quick Start

### Installation
```bash
git clone https://github.com/momominds/codestral-cli.git
cd codestral-cli
./install.sh
```

### Setup API Key
Get your API key from [Mistral Console](https://console.mistral.ai/):
```bash
export MISTRAL_API_KEY="your-api-key"
```

### Usage
```bash
# Interactive mode
codestral-cli

# Single prompt  
codestral-cli "Write a Python function to sort a list"

# With options
codestral-cli "Explain async Python" --max-tokens 500
```

## 💻 Interactive Experience

```bash
$ codestral-cli

🚀 Codestral CLI (Async Mode)
Model: codestral-latest • Streaming: ON • Rich UI: ON

👤 You: How do I handle errors in Python?

╭─────────────────────────────── 🤖 Codestral ────────────────────────────────╮
│ Error handling in Python is done using try-except blocks:                   │
│                                                                              │
│ ```python                                                                    │
│ try:                                                                         │
│     # Code that might raise an exception                                     │
│     result = 10 / 0                                                          │
│ except ZeroDivisionError:                                                    │
│     print("Cannot divide by zero!")                                          │
│ except Exception as e:                                                       │
│     print(f"An error occurred: {e}")                                         │
│ finally:                                                                     │
│     print("This always executes")                                            │
│ ```                                                                          │
╰──────────────────────────── Tokens: 45 • Time: 1.2s ───────────────────────╯

👤 You: /review app.py
🤖 Codestral: [Reviews your code file...]

👤 You: exit
👋 Goodbye!
```

## 🛠️ Developer Tools

Built-in commands accessible with `/command`:

| Command | Description | Example |
|---------|-------------|---------|
| `/explain <cmd>` | Explain shell commands | `/explain docker run -it ubuntu` |
| `/review <file>` | Code review and feedback | `/review src/main.py` |
| `/commit` | Generate commit messages | `/commit` |
| `/debug <error>` | Debug help | `/debug "ImportError: No module named 'requests'"` |
| `/suggest <task>` | Suggest commands | `/suggest "deploy to AWS"` |
| `/analyze <file>` | Code structure analysis | `/analyze package.json` |
| `/test <file>` | Generate unit tests | `/test utils.py` |
| `/docs <code>` | Generate documentation | `/docs "def hello(): return 'world'"` |

## ⚙️ Configuration

### Environment Variables
```bash
export MISTRAL_API_KEY="your-key"              # Required
export MISTRAL_MODEL="codestral-latest"        # Optional
export MISTRAL_MAX_TOKENS=2000                 # Optional
```

### Config File (`~/.codestral/config.json`)
```json
{
  "api_key": "your-key",
  "model": "codestral-latest", 
  "max_tokens": 2000,
  "temperature": 0.1
}
```

## 🔧 Command Line Options

```bash
codestral-cli [prompt] [options]

Arguments:
  prompt                    Prompt to send (if not provided, enters interactive mode)

Options:
  --max-tokens INT         Maximum tokens in response
  --version               Show version information
  --help                  Show help message
```

## 🆘 Troubleshooting

### SSL Certificate Issues
If you get SSL certificate errors:
```bash
# Automatic fix
python3 fix_ssl.py

# Manual fix
pip3 install --upgrade certifi

# Temporary bypass (not recommended for production)
PYTHONHTTPSVERIFY=0 codestral-cli "test prompt"
```

### Common Issues
- **API Key**: Make sure `MISTRAL_API_KEY` is set correctly
- **Dependencies**: Run `pip3 install -r requirements.txt`
- **Permissions**: Run `chmod +x install.sh main.py fix_ssl.py`

## 📚 Documentation

Complete documentation available in the [`docs/`](docs/) directory:

- **[Quick Start Guide](docs/quick-start.md)** - Get up and running in 5 minutes
- **[Commands Reference](docs/commands.md)** - All available commands and tools
- **[Configuration Guide](docs/configuration.md)** - Advanced configuration options
- **[Troubleshooting](docs/troubleshooting.md)** - Solutions for common issues

## 🎯 Key Differences from Traditional CLIs

| Traditional CLI | Codestral CLI |
|----------------|---------------|
| Block and wait | ⚡ Stream live responses |
| Plain text output | 🎨 Rich markdown formatting |
| Single request/response | 💬 Conversational context |
| No developer tools | 🛠️ Built-in code tools |
| Basic error handling | 🔧 Comprehensive troubleshooting |

## 🏗️ Architecture

- **Async Streaming**: Real-time token-by-token responses using `aiohttp`
- **Rich Terminal UI**: Beautiful formatting with `rich` library
- **Modular Tools**: Extensible developer tool system
- **Smart Error Handling**: SSL troubleshooting and helpful error messages
- **Clean Configuration**: Multiple config methods with priority system

## 🤝 Contributing

We welcome contributions! Please see:
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Contribution guidelines
- **[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)** - Community standards
- **[Issues](https://github.com/momominds/codestral-cli/issues)** - Bug reports and feature requests

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **[Mistral AI](https://mistral.ai/)** for the excellent Codestral model
- **[Rich](https://github.com/Textualize/rich)** for beautiful terminal UI
- The Python async ecosystem (`aiohttp`, `asyncio`)
- The open-source community for inspiration and feedback

## 🔗 Links

- **GitHub Repository**: https://github.com/momominds/codestral-cli
- **Mistral AI**: https://mistral.ai/
- **Codestral API**: https://docs.mistral.ai/capabilities/code_generation/
- **Get API Key**: https://console.mistral.ai/

---

**Built with ❤️ for developers who love beautiful, responsive terminal experiences.**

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
