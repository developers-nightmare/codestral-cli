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
  
💻 Interactive Features:
  Just type your question normally for general assistance
  Conversation history is maintained automatically
  Use Ctrl+C to interrupt long responses
  
🎨 Examples:
  > /explain "find . -name '*.py' -exec grep -l 'import os' {} \\;"
  > /suggest "deploy a Python app to AWS"
  > /review myfile.py
  > /commit
  > How do I optimize this SQL query?
  > /test calculator.py
  > /docs "def fibonacci(n): return n if n <= 1 else fib(n-1) + fib(n-2)"
  
⚙️  Configuration:
  Set MISTRAL_API_KEY environment variable or create ~/.codestral/config.json
  """
        )

    @staticmethod
    def print_welcome() -> None:
        """Print welcome message for interactive mode"""
        print("💬 Interactive mode - Ask questions or use commands above")
        print("📝 Pro tip: Use /help <command> for detailed command help")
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
