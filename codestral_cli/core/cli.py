"""
Main CLI interface for Codestral
"""

import argparse
import sys
from typing import List, Optional

from .client import CodestralClient
from .config import ConfigManager
from .exceptions import CodestralError, NetworkError, APIError
from ..ui.loader import LoadingIndicator
from ..ui.banner import BannerPrinter
from ..ui.formatter import ResponseFormatter
from ..tools.base import ToolManager
from ..utils.conversation import ConversationManager


class CodestralCLI:
    """Main CLI interface for Codestral"""
    
    def __init__(self, api_key: Optional[str] = None, config: Optional[ConfigManager] = None):
        try:
            self.config = config or ConfigManager()
            if api_key:
                self.config.set("api_key", api_key)
            
            self.client = CodestralClient(config=self.config)
            self.tool_manager = ToolManager(self.client)
            self.conversation_manager = ConversationManager(
                max_history=self.config.conversation_history_limit
            )
            self.banner_printer = BannerPrinter()
            
        except CodestralError as e:
            self.banner_printer.print_error("Initialization failed", str(e))
            sys.exit(1)
    
    def run_interactive(self) -> None:
        """Run in interactive mode"""
        self.banner_printer.print_main_banner()
        self.banner_printer.print_welcome()
        
        while True:
            try:
                user_input = input("👤 You: ").strip()
                
                if not user_input:
                    continue
                
                # Check for exit commands
                if user_input.lower() in ["exit", "quit", "bye"]:
                    self.banner_printer.print_goodbye()
                    break
                
                # Handle special commands
                if user_input.lower() == "help":
                    self.banner_printer.print_help()
                    continue
                
                if user_input.lower() == "clear":
                    self.conversation_manager.clear_conversation()
                    print("🧹 Conversation cleared!")
                    continue
                
                if user_input.lower() == "config":
                    self._show_config()
                    continue
                
                # Handle tool commands
                if user_input.startswith("/"):
                    self._handle_tool_command(user_input)
                    continue
                
                # Regular conversation
                self._handle_conversation(user_input)
                
            except KeyboardInterrupt:
                print("\n")
                self.banner_printer.print_goodbye()
                break
            except Exception as e:
                self.banner_printer.print_error("Unexpected error", str(e))
    
    def run_single_prompt(self, prompt: str, max_tokens: Optional[int] = None) -> None:
        """Handle single prompt mode"""
        self.banner_printer.print_main_banner()
        
        print(f"👤 Prompt: {prompt}")
        print("─" * 60)
        
        try:
            response = self._get_ai_response([{"role": "user", "content": prompt}], max_tokens)
            formatted_response = ResponseFormatter.format_response(response)
            print(formatted_response)
            
        except Exception as e:
            self.banner_printer.print_error("Failed to get response", str(e))
    
    def run_code_mode(self, prompt: str) -> None:
        """Handle enhanced coding mode"""
        self.banner_printer.print_main_banner()
        
        system_prompt = """You are Codestral, an expert coding assistant. You excel at:
- Writing clean, efficient, and well-documented code
- Explaining complex programming concepts clearly
- Debugging and optimizing code
- Following best practices and coding standards
- Creating complete, runnable examples
- Providing practical, actionable advice

Always provide practical, executable code when possible with clear explanations."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        print(f"👤 Coding request: {prompt}")
        print("─" * 60)
        
        try:
            response = self._get_ai_response(messages, max_tokens=2500)
            formatted_response = ResponseFormatter.format_response(response)
            print(formatted_response)
            
        except Exception as e:
            self.banner_printer.print_error("Failed to get response", str(e))
    
    def _handle_tool_command(self, user_input: str) -> None:
        """Handle tool commands starting with /"""
        # Parse command and arguments
        parts = user_input[1:].split()  # Remove the leading /
        if not parts:
            self.banner_printer.print_error("Empty command")
            return
        
        command = parts[0]
        args = parts[1:] if len(parts) > 1 else []
        
        try:
            # Show loading indicator for tool execution
            with LoadingIndicator(f"🔧 Running {command}"):
                result = self.tool_manager.execute_tool(command, args)
            
            print(result)
            
        except Exception as e:
            self.banner_printer.print_error(f"Tool execution failed", str(e))
    
    def _handle_conversation(self, user_input: str) -> None:
        """Handle regular conversational input"""
        # Add user message to conversation
        self.conversation_manager.add_message("user", user_input)
        
        # Get conversation context
        messages = self.conversation_manager.get_conversation()
        
        try:
            # Get AI response with loading indicator
            response = self._get_ai_response(messages)
            
            # Add AI response to conversation
            self.conversation_manager.add_message("assistant", response)
            
            # Format and display response
            formatted_response = ResponseFormatter.format_response(response)
            print(formatted_response)
            print()  # Extra line for readability
            
        except Exception as e:
            self.banner_printer.print_error("Failed to get response", str(e))
    
    def _get_ai_response(self, messages: List[dict], max_tokens: Optional[int] = None) -> str:
        """Get AI response with proper error handling and loading"""
        try:
            if self.config.show_loader:
                with LoadingIndicator("🤖 Codestral thinking"):
                    return self.client.chat_completion(
                        messages, 
                        max_tokens=max_tokens,
                        show_loader=False  # We're handling the loader here
                    )
            else:
                return self.client.chat_completion(messages, max_tokens=max_tokens, show_loader=False)
                
        except NetworkError as e:
            raise Exception(f"Network issue: {str(e)}")
        except APIError as e:
            if e.status_code == 401:
                raise Exception("Invalid API key. Please check your MISTRAL_API_KEY.")
            elif e.status_code == 429:
                raise Exception("Rate limit exceeded. Please wait and try again.")
            else:
                raise Exception(f"API error ({e.status_code}): {str(e)}")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")
    
    def _show_config(self) -> None:
        """Display current configuration"""
        print("\n⚙️  Current Configuration:")
        print("─" * 40)
        print(f"Model: {self.config.model}")
        print(f"Base URL: {self.config.base_url}")
        print(f"Max Tokens: {self.config.max_tokens}")
        print(f"Temperature: {self.config.temperature}")
        print(f"Timeout: {self.config.timeout}s")
        print(f"Show Loader: {self.config.show_loader}")
        print(f"History Limit: {self.config.conversation_history_limit}")
        print(f"API Key: {'✅ Set' if self.config.api_key else '❌ Not set'}")
        
        # Show conversation stats
        summary = self.conversation_manager.get_conversation_summary()
        if summary["total_messages"] > 0:
            print(f"\n💬 Conversation: {summary['user_messages']} user, {summary['assistant_messages']} assistant messages")
        
        print()


def create_argument_parser() -> argparse.ArgumentParser:
    """Create and configure argument parser"""
    parser = argparse.ArgumentParser(
        description="Codestral CLI - AI-powered coding assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  codestral-cli                                    # Interactive mode
  codestral-cli -p "Write a Python web scraper"   # Single prompt
  codestral-cli -c "Create a REST API in Flask"   # Coding mode
  codestral-cli --code "Debug this JavaScript"    # Coding mode
  
Available tools (use in interactive mode):
  /explain <command>   - Explain shell commands
  /suggest <task>      - Suggest commands for tasks  
  /review <file>       - Review code files
  /analyze <file>      - Analyze code structure
  /commit              - Generate commit messages
  /debug <error>       - Help debug errors
  /test <file>         - Generate unit tests
  /docs <code>         - Generate documentation
        """,
    )

    parser.add_argument(
        "-p", "--prompt", 
        type=str, 
        help="Single prompt to send to Codestral"
    )

    parser.add_argument(
        "-c", "--code",
        type=str,
        help="Coding-focused prompt with enhanced system instructions",
    )

    parser.add_argument(
        "--max-tokens",
        type=int,
        help="Maximum tokens in response (overrides config)",
    )
    
    parser.add_argument(
        "--no-loader",
        action="store_true",
        help="Disable loading animations"
    )

    parser.add_argument(
        "--config",
        type=str,
        help="Path to custom config file"
    )

    parser.add_argument(
        "--version", 
        action="version", 
        version="Codestral CLI 2.0.0"
    )

    return parser


def main() -> None:
    """Main entry point"""
    parser = create_argument_parser()
    args = parser.parse_args()
    
    try:
        # Handle config path
        config = None
        if args.config:
            from pathlib import Path
            config = ConfigManager(Path(args.config))
        else:
            config = ConfigManager()
        
        # Handle loader setting
        if args.no_loader:
            config.set("show_loader", False)
        
        # Initialize CLI
        cli = CodestralCLI(config=config)
        
        # Route to appropriate mode
        if args.code:
            cli.run_code_mode(args.code)
        elif args.prompt:
            cli.run_single_prompt(args.prompt, args.max_tokens)
        else:
            cli.run_interactive()
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()