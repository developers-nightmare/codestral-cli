# 📚 Codestral CLI Documentation

Complete documentation for the GitHub Copilot-style Codestral CLI.

## 📖 Table of Contents

- [Quick Start](quick-start.md)
- [Installation Guide](installation.md) 
- [Configuration](configuration.md)
- [Commands Reference](commands.md)
- [Troubleshooting](troubleshooting.md)
- [API Reference](api.md)
- [Development Guide](development.md)

## 🚀 What is Codestral CLI?

Codestral CLI is a modern, GitHub Copilot-style terminal interface for Mistral's Codestral AI model. It provides:

- **Real-time streaming responses** - See AI responses token-by-token as they generate
- **Rich terminal UI** - Beautiful formatting with live updates and markdown support
- **Developer tools** - Built-in commands for code review, debugging, and explanation
- **Async architecture** - Non-blocking, responsive interface
- **Simple usage** - Just `codestral-cli "your prompt"` or interactive mode

## ⚡ Quick Example

```bash
# Install
git clone https://github.com/momominds/codestral-cli.git
cd codestral-cli
./install.sh

# Configure
export MISTRAL_API_KEY="your-api-key"

# Use it!
codestral-cli "Write a Python function to parse JSON"
```

## 🎯 Key Features

### Real-time Streaming
Unlike traditional CLIs that block and dump responses, Codestral CLI streams responses live:

```bash
👤 You: Explain async Python
🤖 Codestral: [streaming live token-by-token...]
```

### Developer Tools
Built-in commands for common development tasks:

```bash
/explain ls -la          # Explain shell commands
/review myfile.py        # Code review
/commit                  # Generate commit messages
/debug "error message"   # Debug help
```

### Rich Terminal Experience
- Beautiful markdown formatting
- Live progress indicators
- Error handling with helpful suggestions
- SSL troubleshooting tools

## 🔗 Links

- **GitHub Repository**: https://github.com/momominds/codestral-cli
- **Issues & Support**: https://github.com/momominds/codestral-cli/issues
- **Mistral API**: https://console.mistral.ai/
- **Codestral Model**: https://mistral.ai/news/codestral/

## 📄 License

MIT License - see [LICENSE](../LICENSE) for details.