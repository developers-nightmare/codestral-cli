"""
Banner and help text display
"""

from typing import Optional


class BannerPrinter:
    """Handles printing banners and help information"""

    @staticmethod
    def print_main_banner(version: str = "2.0.0", model: str = "codestral-latest") -> None:
        """Print the main CLI banner"""
        print(
            f"""
🚀 Codestral CLI v{version}
💡 AI-powered coding assistant with enhanced tools
🔗 Model: {model}
🛠️  Type 'help' for available commands
{'─' * 60}"""
        )

    @staticmethod
    def print_help() -> None:
        """Print comprehensive help information"""
        print(
            """
🛠️  Available Commands:

📝 Basic Commands:
  help              - Show this help message
  clear             - Clear conversation history
  exit/quit/bye     - Exit the CLI
  config            - Show current configuration
  
🔧 Developer Tools:
  /explain <cmd>    - Explain a shell command
  /suggest <task>   - Suggest commands for a task  
  /review <file>    - Review code in a file
  /analyze <file>   - Analyze a code file
  /commit           - Generate commit message from git diff
  /debug <error>    - Help debug an error message
  /test <file>      - Generate tests for code
  /docs <code>      - Generate documentation
  
🤖 Smart Features (Enhanced):
  • Native Function Calling - Codestral AI selects tools automatically
  • "review my code.py" → Automatically runs /review with function calling
  • "debug this error: ..." → Automatically runs /debug with structured args
  • "analyze main.py" → Automatically runs /analyze with proper parameters
  • Streaming responses for real-time interactions
  
🔌 Plugin System:
  /plugins          - List loaded plugins
  /plugins info <name> - Show plugin information
  /plugins reload <name> - Reload a plugin
  
🧠 AI Modules:
  /modules          - List available AI modules
  /modules test <name> - Test an AI module
  
⚡ Function Calling:
  /function-calling - Show function calling status
  /function-calling enable/disable - Toggle function calling
  /function-calling test - Test function calling
  /function-calling tools - List available tools
  
💻 Interactive Features:
  • Just type your question normally for general assistance
  • AI automatically suggests and runs appropriate tools
  • Modular architecture prevents breaking when adding features
  • Conversation history is maintained automatically
  • Use Ctrl+C to interrupt long responses

🎨 Examples:
  > review my code.py                    # Auto-executes /review via function calling
  > analyze main.py for bugs             # Auto-executes /analyze with structured args
  > debug this error: ImportError...     # Auto-executes /debug with parsed error
  > /explain "find . -name '*.py'"       # Manual tool usage
  > /commit                              # Generate commit message
  > How do I optimize this SQL query?    # General conversation with streaming
  > /plugins                             # List available plugins
  > /function-calling test               # Test enhanced features

⚙️  Configuration:
  Set MISTRAL_API_KEY environment variable or create ~/.codestral/config.json
"""
        )

    @staticmethod
    def print_welcome() -> None:
        """Print welcome message for interactive mode"""
        print("💬 Interactive mode with Enhanced Codestral Function Calling")
        print("🚀 NEW: Native AI tool selection with streaming & structured arguments!")
        print("📝 Pro tip: Say 'review code.py' or 'debug this error' for automatic execution")
        print("⚡ Use /function-calling to manage enhanced features")
        print()

    @staticmethod
    def print_goodbye() -> None:
        """Print goodbye message"""
        print("👋 Thanks for using Codestral CLI! Happy coding! 🚀")

    @staticmethod
    def print_error(message: str, details: Optional[str] = None) -> None:
        """Print formatted error message"""
        print(f"❌ Error: {message}")
        if details:
            print(f"   Details: {details}")

    @staticmethod
    def print_success(message: str) -> None:
        """Print formatted success message"""
        print(f"✅ {message}")

    @staticmethod
    def print_info(message: str) -> None:
        """Print formatted info message"""
        print(f"ℹ️  {message}")

    @staticmethod
    def print_warning(message: str) -> None:
        """Print formatted warning message"""
        print(f"⚠️  {message}")
