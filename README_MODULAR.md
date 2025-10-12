# 🚀 Codestral CLI v2.0 - Modular Architecture

A comprehensive, modular AI-powered coding assistant using **Codestral** as the AI provider, designed for easy maintenance, extension, and customization.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Codestral](https://img.shields.io/badge/AI-Codestral-purple.svg)](https://codestral.mistral.ai/)

## 🌟 New Features v2.0

- 🔧 **Modular Architecture** - Easy to extend, maintain, and customize
- ⚡ **Enhanced Loading Indicators** - Beautiful animated loaders during API calls
- 🛠️ **Comprehensive Tool System** - Built-in tools for common development tasks
- 💬 **Advanced Conversation Management** - Persistent history and context
- 🎨 **Rich Formatting** - Improved response formatting and display
- 📁 **Smart File Handling** - Automatic language detection and file analysis
- ⚙️ **Flexible Configuration** - Multiple config options and environment support

## 🏗️ Architecture Overview

```
codestral_cli/
├── core/                   # Core functionality
│   ├── client.py          # API client with robust error handling
│   ├── cli.py             # Main CLI interface and interaction logic
│   ├── config.py          # Configuration management
│   └── exceptions.py      # Custom exception hierarchy
├── ui/                    # User interface components
│   ├── loader.py          # Loading indicators and progress bars
│   ├── banner.py          # Banners, help text, and messages
│   └── formatter.py       # Response formatting utilities
├── tools/                 # Extensible tool system
│   ├── base.py           # Base tool classes and manager
│   ├── code_tools.py     # Code analysis, review, testing tools
│   ├── git_tools.py      # Git operations and commit generation
│   ├── shell_tools.py    # Command explanation and suggestions
│   └── debug_tools.py    # Error debugging and analysis
└── utils/                # Utility modules
    ├── file_handler.py   # File operations and language detection
    └── conversation.py   # Conversation history management
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Key
```bash
export MISTRAL_API_KEY="your-api-key-here"
```

### 3. Run the CLI
```bash
# Interactive mode with all features
python3 main.py

# Single prompt
python3 main.py -p "Write a Python function to sort a list"

# Enhanced coding mode  
python3 main.py -c "Create a REST API in Flask"

# Install as system command
pip install -e .
codestral-cli  # Now available system-wide
```

## 🛠️ Built-in Tools

### 📝 Code Tools
- `/analyze <file>` - Comprehensive code analysis
- `/review <file>` - Detailed code review with suggestions
- `/test <file>` - Generate unit tests
- `/docs <code>` - Generate documentation

### 🔧 Git Tools  
- `/commit` - Generate conventional commit messages
- `/git <query>` - Git workflow advice and commands

### 💻 Shell Tools
- `/explain <command>` - Explain complex shell commands
- `/suggest <task>` - Suggest commands for tasks

### 🐛 Debug Tools
- `/debug <error>` - Analyze and fix errors

## 🎯 Usage Examples

### Interactive Mode
```bash
$ python3 main.py

🚀 Codestral CLI v2.0
💡 AI-powered coding assistant with enhanced tools
🔗 Model: codestral-latest
🛠️  Type 'help' for available commands
────────────────────────────────────────────────────────────

💬 Interactive mode - Ask questions or use commands above
📝 Pro tip: Use /help <command> for detailed command help

👤 You: /analyze main.py
🔧 Running analyze...
📄 Analyzing main.py...
🤖 This file serves as the entry point for the Codestral CLI...
```

### Code Analysis
```bash
👤 You: /review myproject/api.py
🔧 Running review...
🤖 Conducting code review for api.py:

🔍 Code Quality:
- Good separation of concerns
- Clear naming conventions
- Proper error handling

🛡️ Best Practices:
- Consider adding input validation
- Add logging for debugging
...
```

### Git Integration
```bash
👤 You: /commit
🔧 Running commit...
🤖 Based on your changes, here are commit message suggestions:

1. feat: add user authentication system
2. feat: implement JWT-based auth with bcrypt
3. add: user login and registration endpoints

Recommended: Option 1 (most concise and conventional)
```

## ⚙️ Configuration

### Environment Variables
```bash
export MISTRAL_API_KEY="your-key"
export MISTRAL_MODEL="codestral-latest"      # Optional
export MISTRAL_BASE_URL="https://..."       # Optional
```

### Config File (`~/.codestral/config.json`)
```json
{
  "model": "codestral-latest",
  "max_tokens": 2000,
  "temperature": 0.1,
  "timeout": 60,
  "show_loader": true,
  "conversation_history_limit": 10
}
```

### Command Line Options
```bash
python3 main.py --config /path/to/config.json  # Custom config
python3 main.py --no-loader                    # Disable animations
python3 main.py --max-tokens 3000             # Override token limit
```

## 🔧 Extending the System

### Adding New Tools

1. **Create a tool class**:
```python
# codestral_cli/tools/my_tool.py
from .base import BaseTool

class MyCustomTool(BaseTool):
    @property
    def name(self) -> str:
        return "mytool"
    
    @property  
    def description(self) -> str:
        return "Description of what my tool does"
    
    def execute(self, args: List[str]) -> str:
        # Tool implementation
        return "Tool result"
```

2. **Register the tool**:
```python
# In tools/base.py _register_default_tools method
from .my_tool import MyCustomTool
default_tools.append(MyCustomTool(self.client))
```

### Adding New UI Components

```python
# codestral_cli/ui/my_component.py
class MyComponent:
    @staticmethod
    def display_something(data):
        # Custom display logic
        pass
```

### Custom Exception Handling

```python
# codestral_cli/core/exceptions.py
class MyCustomError(CodestralError):
    """Custom error for specific use cases"""
    pass
```

## 📊 Comparison: v1.0 vs v2.0

| Feature | v1.0 | v2.0 |
|---------|------|------|
| **Architecture** | Monolithic | Modular |
| **Tools** | Basic | 9+ specialized tools |
| **Loading** | Static text | Animated indicators |
| **Error Handling** | Basic | Comprehensive hierarchy |
| **Configuration** | Environment only | Multi-source + file |
| **Conversation** | Simple history | Advanced management |
| **Extensibility** | Hard to modify | Plugin-like system |
| **File Handling** | Basic | Smart detection + analysis |
| **Documentation** | Minimal | Comprehensive |

## 🧪 Testing

```bash
# Test imports
python3 -c "from codestral_cli.core.cli import main; print('✅ Import successful')"

# Test help system
python3 main.py --help

# Test without API key (should show proper error)
unset MISTRAL_API_KEY && python3 main.py

# Test tool system
python3 main.py -p "test prompt"
```

## 🤝 Contributing

The modular architecture makes contributions easier:

1. **Tools**: Add new tools in `tools/` directory
2. **UI**: Enhance interface components in `ui/` 
3. **Core**: Improve core functionality in `core/`
4. **Utils**: Add utilities in `utils/`

### Development Setup
```bash
git clone <repository>
cd codestral-cli
pip install -r requirements-dev.txt
pip install -e .  # Editable install
```

### Code Structure Guidelines
- Each module has a single responsibility
- Use type hints and docstrings
- Follow the existing error handling patterns
- Add tests for new functionality

## 📝 Migration from v1.0

If you're using the old CLI:

1. **Backup**: Export any important conversations
2. **Update**: Pull the new modular code  
3. **Config**: Move API key to environment or config file
4. **Test**: Verify functionality with `python3 main.py --help`

The new system is backward compatible with the same command-line arguments.

## 🔗 Links

- [Codestral by Mistral AI](https://codestral.mistral.ai/)
- [GitHub Copilot CLI](https://github.com/github/copilot-cli)
- [Contributing Guide](CONTRIBUTING.md)

---

**Built with ❤️ for developer productivity**

*Modular • Extensible • Production-Ready*