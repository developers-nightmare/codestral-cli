"""
Main CLI interface for Codestral
"""

import argparse
import sys
from typing import List, Optional, Dict, Any

from .client import CodestralClient
from .enhanced_client import EnhancedCodestralClient
from .config import ConfigManager
from .exceptions import CodestralError, NetworkError, APIError
from .agent import SmartAgent
from .codestral_function_calling import EnhancedCodestralAgent, CodestralFunctionCaller, CodestralStreamingFunctionCaller
from .dynamic_function_calling import DynamicFunctionCaller
from .ai_modules import AIModuleManager, ModularToolAdapter
from .plugin_system import PluginManager
from ..ui.loader import LoadingIndicator
from ..ui.banner import BannerPrinter
from ..ui.formatter import ResponseFormatter
from ..tools.base import ToolManager
from ..utils.conversation import ConversationManager


class CodestralCLI:
    """Main CLI interface for Codestral"""

    def __init__(
        self, api_key: Optional[str] = None, config: Optional[ConfigManager] = None
    ):
        # Initialize banner printer first so it's available for error handling
        self.banner_printer = BannerPrinter()
        
        try:
            self.config = config or ConfigManager()
            if api_key:
                self.config.set("api_key", api_key)

            # Initialize both standard and enhanced clients
            self.client = CodestralClient(config=self.config)
            self.enhanced_client = EnhancedCodestralClient(config=self.config)
            
            # Initialize modular AI system
            self.ai_module_manager = AIModuleManager(self.client)
            
            # Initialize plugin system
            self.plugin_manager = PluginManager(self.client)
            self.plugin_manager.initialize()
            
            # Initialize traditional tool manager (with plugin tools)
            self.tool_manager = ToolManager(self.client)
            # Add plugin tools to traditional manager for backward compatibility
            for tool_name in self.plugin_manager.list_tools():
                tool = self.plugin_manager.get_tool(tool_name)
                if tool:
                    self.tool_manager.tools[tool_name] = tool
            
            # Initialize enhanced Codestral agent with function calling
            self.enhanced_agent = EnhancedCodestralAgent(self.enhanced_client, self.tool_manager)
            
            # Initialize dynamic function calling system (modern AI assistant style)
            self.dynamic_caller = DynamicFunctionCaller(self.client)
            
            # Keep original smart agent as fallback
            self.smart_agent = SmartAgent(self.client, self.tool_manager)
            
            # Initialize function calling components
            self.function_caller = CodestralFunctionCaller(self.enhanced_client, self.tool_manager)
            self.streaming_caller = CodestralStreamingFunctionCaller(self.enhanced_client, self.tool_manager)
            
            # Initialize modular tool adapter
            self.modular_adapter = ModularToolAdapter(self.ai_module_manager)
            
            self.conversation_manager = ConversationManager(
                max_history=self.config.conversation_history_limit
            )

            # Configuration for enhanced features
            self.use_function_calling = True  # Enable by default
            self.use_streaming = self.config.show_loader  # Use streaming if loader is enabled

        except CodestralError as e:
            self.banner_printer.print_error("Initialization failed", str(e))
            sys.exit(1)

    def run_interactive(self) -> None:
        """Run in interactive mode"""
        self.banner_printer.print_main_banner(model=self.config.model)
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
        self.banner_printer.print_main_banner(model=self.config.model)

        print(f"👤 Prompt: {prompt}")
        print("─" * 60)

        try:
            response = self._get_ai_response(
                [{"role": "user", "content": prompt}], max_tokens
            )
            formatted_response = ResponseFormatter.format_response(response)
            print(formatted_response)

        except Exception as e:
            self.banner_printer.print_error("Failed to get response", str(e))

    def run_code_mode(self, prompt: str) -> None:
        """Handle enhanced coding mode"""
        self.banner_printer.print_main_banner(model=self.config.model)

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
            {"role": "user", "content": prompt},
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
        """Handle tool commands starting with / using enhanced system"""
        # Parse command and arguments
        parts = user_input[1:].split()  # Remove the leading /
        if not parts:
            self.banner_printer.print_error("Empty command")
            return

        command = parts[0]
        args = parts[1:] if len(parts) > 1 else []

        # Special commands for system management
        if command == "config":
            self._show_config()
            return
            
        if command == "plugins":
            self._handle_plugin_commands(args)
            return
        
        if command == "modules":
            self._handle_module_commands(args)
            return
        
        if command == "function-calling":
            self._handle_function_calling_commands(args)
            return

        try:
            # Show loading indicator for tool execution
            with LoadingIndicator(f"🔧 Running {command}"):
                
                # Try enhanced function calling first if enabled
                if self.use_function_calling:
                    try:
                        # Convert manual command to function call format
                        result = self._execute_manual_function_call(command, args)
                        if result and not result.startswith("❌"):
                            print(result)
                            return
                    except Exception as e:
                        print(f"Function calling failed for /{command}, trying traditional method")
                
                # Try plugin manager (newer system)
                result = self.plugin_manager.execute_tool(command, args)
                
                # If tool not found in plugins, try traditional tool manager
                if result.startswith("❌ Unknown tool"):
                    result = self.tool_manager.execute_tool(command, args)
                
                # If still not found, try modular AI system
                if result.startswith("❌ Unknown command") or result.startswith("❌ Unknown tool"):
                    modular_result = self.modular_adapter.adapt_tool_request(command, args)
                    if 'error' not in modular_result:
                        result = modular_result.get('analysis', modular_result.get('review', 
                                  modular_result.get('documentation', modular_result.get('tests',
                                  modular_result.get('debug_analysis', str(modular_result))))))

            print(result)

        except Exception as e:
            self.banner_printer.print_error(f"Tool execution failed", str(e))

    def _execute_manual_function_call(self, command: str, args: List[str]) -> Optional[str]:
        """Execute a manual tool command using function calling"""
        try:
            # Check if tool exists
            tool = self.tool_manager.get_tool(command)
            if not tool:
                return None
            
            # Convert args list to function arguments dict
            arguments = self._convert_args_to_function_arguments(tool, args)
            
            # Execute using function calling mechanism
            result = self.tool_manager.execute_function_call(command, arguments)
            return f"🔧 Function call result:\n{result}"
            
        except Exception as e:
            return f"❌ Function call execution failed: {str(e)}"

    def _convert_args_to_function_arguments(self, tool, args: List[str]) -> Dict[str, Any]:
        """Convert args list to function calling arguments dict"""
        arguments = {}
        tool_name = tool.name.lower()
        
        if not args:
            return arguments
        
        # Map based on tool type and argument patterns
        if tool_name in ['analyze', 'review', 'test', 'docs'] and args:
            arguments['file_path'] = args[0]
        elif tool_name == 'debug' and args:
            arguments['error_message'] = args[0]
            if len(args) > 1:
                arguments['context'] = ' '.join(args[1:])
        elif tool_name in ['explain', 'suggest'] and args:
            arguments['command'] = ' '.join(args)
        elif tool_name in ['commit', 'git'] and args:
            arguments['message'] = ' '.join(args)
        else:
            # Default mapping
            if args:
                arguments['input'] = ' '.join(args)
        
        return arguments
    
    def _handle_function_calling_commands(self, args: List[str]) -> None:
        """Handle function calling management commands"""
        if not args:
            status = "✅ Enabled" if self.use_function_calling else "❌ Disabled"
            streaming_status = "✅ Enabled" if self.use_streaming else "❌ Disabled" 
            print(f"\n🔧 Function Calling Status: {status}")
            print(f"🌊 Streaming Status: {streaming_status}")
            print(f"📡 Enhanced Client: ✅ Available")
            
            # Test connection
            try:
                if self.enhanced_client.validate_connection():
                    print(f"🔗 API Connection: ✅ Working")
                else:
                    print(f"🔗 API Connection: ❌ Failed")
            except:
                print(f"🔗 API Connection: ❌ Error")
            print()
            return
        
        subcommand = args[0].lower()
        
        if subcommand == "enable":
            self.use_function_calling = True
            print("✅ Function calling enabled")
        
        elif subcommand == "disable":
            self.use_function_calling = False
            print("❌ Function calling disabled")
        
        elif subcommand == "test":
            self._test_function_calling()
        
        elif subcommand == "stream":
            if len(args) > 1:
                if args[1].lower() == "on":
                    self.use_streaming = True
                    print("✅ Streaming enabled")
                elif args[1].lower() == "off":
                    self.use_streaming = False
                    print("❌ Streaming disabled")
            else:
                status = "on" if self.use_streaming else "off"
                print(f"🌊 Streaming is {status}")
        
        elif subcommand == "tools":
            self._show_function_calling_tools()
        
        else:
            print("Usage: /function-calling [enable|disable|test|stream on/off|tools]")

    def _test_function_calling(self) -> None:
        """Test function calling capabilities"""
        print("🧪 Testing function calling...")
        
        try:
            # Test basic function calling
            test_input = "analyze main.py for bugs"
            plan = self.function_caller.process_user_input_with_function_calling(test_input)
            
            if plan['type'] == 'function_calls':
                print("✅ Function calling working - tools detected")
                tool_calls = plan.get('tool_calls', [])
                for call in tool_calls:
                    print(f"   🔧 Tool: {call.get('name', 'unknown')}")
            elif plan['type'] == 'conversation':
                print("✅ Function calling working - conversation mode")
            else:
                print(f"⚠️ Unexpected response type: {plan['type']}")
                
        except Exception as e:
            print(f"❌ Function calling test failed: {e}")

    def _show_function_calling_tools(self) -> None:
        """Show available tools for function calling"""
        print("\n🔧 Available Tools for Function Calling:")
        print("─" * 50)
        
        try:
            tools_schema = self.function_caller.get_available_tools_schema()
            
            for tool in tools_schema:
                func_info = tool.get('function', {})
                name = func_info.get('name', 'unknown')
                desc = func_info.get('description', 'No description')
                params = func_info.get('parameters', {}).get('properties', {})
                
                print(f"📦 {name}")
                print(f"   📝 {desc}")
                if params:
                    print(f"   🔧 Parameters: {', '.join(params.keys())}")
                print()
                
        except Exception as e:
            print(f"❌ Could not retrieve function calling tools: {e}")
    
    def _handle_plugin_commands(self, args: List[str]) -> None:
        """Handle plugin management commands"""
        if not args:
            # List all plugins
            plugins = self.plugin_manager.list_plugins()
            print("\n🔌 Loaded Plugins:")
            print("─" * 40)
            for plugin in plugins:
                print(f"  📦 {plugin['name']} v{plugin['version']} - {plugin['description']}")
            print()
            return
        
        subcommand = args[0]
        
        if subcommand == "reload" and len(args) > 1:
            plugin_name = args[1]
            if self.plugin_manager.reload_plugin(plugin_name):
                print(f"✅ Plugin '{plugin_name}' reloaded successfully")
            else:
                print(f"❌ Failed to reload plugin '{plugin_name}'")
        
        elif subcommand == "info" and len(args) > 1:
            plugin_name = args[1]
            info = self.plugin_manager.get_plugin_info(plugin_name)
            if info:
                print(f"\n📦 Plugin: {info['name']}")
                print(f"Version: {info['version']}")
                print(f"Author: {info['author']}")
                print(f"Description: {info['description']}")
                if info['dependencies']:
                    print(f"Dependencies: {', '.join(info['dependencies'])}")
                if info['tags']:
                    print(f"Tags: {', '.join(info['tags'])}")
            else:
                print(f"❌ Plugin '{plugin_name}' not found")
        else:
            print("Usage: /plugins [list|reload <name>|info <name>]")
    
    def _handle_module_commands(self, args: List[str]) -> None:
        """Handle AI module management commands"""
        if not args:
            # List all modules
            modules = self.ai_module_manager.list_modules()
            print("\n🧠 AI Modules:")
            print("─" * 40)
            for module_name in modules:
                print(f"  🤖 {module_name}")
            print()
            return
        
        subcommand = args[0]
        
        if subcommand == "test" and len(args) > 1:
            module_name = args[1]
            test_data = {"code": "print('hello world')", "language": "python"}
            result = self.ai_module_manager.process_with_module(module_name, test_data)
            print(f"🧪 Testing module '{module_name}':")
            print(result)
        else:
            print("Usage: /modules [list|test <name>]")

    def _handle_conversation(self, user_input: str) -> None:
        """Handle regular conversational input with modern dynamic function calling"""
        
        # Try dynamic function calling first (modern AI assistant approach)
        if self.use_function_calling:
            try:
                print("🤖 Processing with dynamic AI assistant...")
                result = self.dynamic_caller.process_request(user_input)
                print(result)
                return
                
            except Exception as e:
                print(f"🔧 Dynamic function calling unavailable, using enhanced mode: {e}")
        
        # Fallback to enhanced function calling
        if self.use_function_calling:
            try:
                plan = self.enhanced_agent.process_user_input(user_input, use_function_calling=True)
                
                # If function calling found tools to execute with high confidence
                if (plan['type'] == 'function_calls' and 
                    plan['confidence'] > 0.7 and 
                    self._user_wants_auto_execution(plan)):
                    
                    print(f"🤖 {plan['explanation']}")
                    result = self.enhanced_agent.execute_plan(plan)
                    print(result)
                    return
                
                # If function calling suggests tools with medium confidence, ask user
                elif (plan['type'] == 'function_calls' and 
                      plan['confidence'] > 0.5):
                    
                    tool_names = [call.get('name', 'unknown') for call in plan.get('tool_calls', [])]
                    tools_str = ', '.join(tool_names)
                    response = input(f"🤖 I think you want to use these tools: {tools_str}. Execute? (y/N): ").strip().lower()
                    
                    if response in ['y', 'yes']:
                        result = self.enhanced_agent.execute_plan(plan)
                        print(result)
                        return
                
                # If it's a conversation response from function calling
                elif plan['type'] == 'conversation' and 'content' in plan:
                    print(f"🤖 {plan['content']}")
                    return
                    
            except Exception as e:
                print(f"🔧 Enhanced function calling unavailable, using standard mode: {e}")
        
        # Fallback to original smart agent for pattern-based detection
        try:
            plan = self.smart_agent.process_user_input(user_input)
            
            # If smart agent suggests tool execution with high confidence
            if (plan['type'] == 'tool_execution' and 
                plan['confidence'] > 0.7 and 
                self._user_wants_auto_execution(plan)):
                
                print(f"🤖 {plan['explanation']}")
                result = self.smart_agent.execute_plan(plan)
                print(result)
                return
                
            # If smart agent has medium confidence, ask user
            elif (plan['type'] == 'tool_execution' and 
                  plan['confidence'] > 0.5):
                
                response = input(f"🤖 I think you want to use the '{plan['tool']}' tool. Execute it? (y/N): ").strip().lower()
                if response in ['y', 'yes']:
                    result = self.smart_agent.execute_plan(plan)
                    print(result)
                    return
                    
        except Exception as e:
            print(f"🔧 Smart agent unavailable, using normal conversation: {e}")
        
        # Normal conversation mode
        # Add user message to conversation
        self.conversation_manager.add_message("user", user_input)

        # Get conversation context
        messages = self.conversation_manager.get_conversation()

        try:
            # Get AI response with loading indicator
            if self.use_streaming and self.config.show_loader:
                self._handle_streaming_response(messages)
            else:
                response = self._get_ai_response(messages)
                
                # Add AI response to conversation
                self.conversation_manager.add_message("assistant", response)

                # Format and display response
                formatted_response = ResponseFormatter.format_response(response)
                print(formatted_response)
                print()  # Extra line for readability

        except Exception as e:
            self.banner_printer.print_error("Failed to get response", str(e))

    def _handle_streaming_response(self, messages: List[Dict]) -> None:
        """Handle streaming conversation response"""
        try:
            collected_response = ""
            print("🤖 Codestral: ", end="", flush=True)
            
            def stream_callback(content: str, is_done: bool):
                nonlocal collected_response
                if not is_done and content:
                    collected_response += content
                    print(content, end="", flush=True)
                elif is_done:
                    print()  # New line when done
            
            success = self.enhanced_client.chat_completion_stream(
                messages=messages,
                callback=stream_callback,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
            
            if success and collected_response:
                # Add response to conversation
                self.conversation_manager.add_message("assistant", collected_response)
                print()  # Extra line for readability
            
        except Exception as e:
            print(f"\n❌ Streaming failed: {e}")
            # Fallback to regular response
            response = self._get_ai_response(messages)
            self.conversation_manager.add_message("assistant", response)
            formatted_response = ResponseFormatter.format_response(response)
            print(formatted_response)
            print()
    
    def _user_wants_auto_execution(self, plan: Dict[str, Any]) -> bool:
        """
        Determine if user likely wants automatic execution based on plan confidence
        and input patterns. This prevents annoying the user with unnecessary prompts.
        """
        # High confidence auto-execution for common patterns
        if plan.get('confidence', 0) > 0.8:
            return True
        
        # For function calls, check if all required parameters are provided
        if plan['type'] == 'function_calls':
            tool_calls = plan.get('tool_calls', [])
            for call in tool_calls:
                tool_name = call.get('name', '')
                arguments = call.get('arguments', {})
                
                tool = self.tool_manager.get_tool(tool_name)
                if tool:
                    # Check if all required parameters are provided
                    schema = tool.to_codestral_schema()
                    required_params = schema.get('function', {}).get('parameters', {}).get('required', [])
                    
                    # If required params are missing, don't auto-execute
                    for param in required_params:
                        if param not in arguments or not arguments[param]:
                            return False
        
        # For traditional tool execution plans
        elif plan['type'] == 'tool_execution':
            tool_name = plan.get('tool', '')
            tool = self.tool_manager.get_tool(tool_name)
            if tool:
                schema = tool.to_json_schema()
                required_params = schema.get('function', {}).get('parameters', {}).get('required', [])
                if required_params and len(plan.get('args', [])) < len(required_params):
                    return False
        
        return plan.get('confidence', 0) > 0.75

    def _get_ai_response(
        self, messages: List[dict], max_tokens: Optional[int] = None
    ) -> str:
        """Get AI response with proper error handling and loading"""
        try:
            if self.config.show_loader:
                with LoadingIndicator("🤖 Codestral thinking"):
                    return self.client.chat_completion(
                        messages,
                        max_tokens=max_tokens,
                    )
            else:
                return self.client.chat_completion(
                    messages, max_tokens=max_tokens
                )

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
        """Display current configuration with enhanced features"""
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
        
        # Enhanced features status
        print("\n🚀 Enhanced Features:")
        print("─" * 40)
        print(f"Function Calling: {'✅ Enabled' if self.use_function_calling else '❌ Disabled'}")
        print(f"Streaming: {'✅ Enabled' if self.use_streaming else '❌ Disabled'}")
        print(f"Smart Agent: ✅ Available")
        print(f"AI Modules: ✅ {len(self.ai_module_manager.list_modules())} modules")
        print(f"Plugin System: ✅ {len(self.plugin_manager.list_plugins())} plugins")
        
        # Tool counts
        traditional_tools = len(self.tool_manager.list_tools())
        plugin_tools = len(self.plugin_manager.list_tools())
        print(f"Traditional Tools: {traditional_tools}")
        print(f"Plugin Tools: {plugin_tools}")

        # Show conversation stats
        summary = self.conversation_manager.get_conversation_summary()
        if summary["total_messages"] > 0:
            print(
                f"\n💬 Conversation: {summary['user_messages']} user, {summary['assistant_messages']} assistant messages"
            )

        # Connection test
        try:
            if hasattr(self.enhanced_client, 'validate_connection') and self.enhanced_client.validate_connection():
                print(f"🔗 API Connection: ✅ Working")
            else:
                print(f"🔗 API Connection: ⚠️ Untested")
        except:
            print(f"🔗 API Connection: ❌ Error")

        print()


def create_argument_parser() -> argparse.ArgumentParser:
    """Create and configure argument parser"""
    parser = argparse.ArgumentParser(
        description="Codestral CLI - AI-powered coding assistant (like GitHub Copilot)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  codestral-cli                                    # Interactive mode
  codestral-cli "Write a Python web scraper"      # Single prompt
  
Interactive commands:
  /explain <command>   - Explain shell commands
  /review <file>       - Review code files
  /commit              - Generate commit messages
  /debug <error>       - Help debug errors
        """,
    )

    parser.add_argument(
        "prompt", 
        nargs="?", 
        help="Prompt to send to Codestral (if not provided, enters interactive mode)"
    )

    parser.add_argument(
        "--max-tokens",
        type=int,
        help="Maximum tokens in response"
    )

    parser.add_argument("--version", action="version", version="Codestral CLI 2.1.0")

    return parser


def main() -> None:
    """Main entry point for enhanced Codestral CLI"""
    import argparse
    import signal
    import sys
    
    # Bulletproof exit function
    def force_exit():
        try:
            sys.exit(0)
        except:
            import os
            os._exit(0)
    
    # Signal handler
    def signal_handler(signum, frame):
        print(f"\n🛑 Exiting (Signal {signum})")
        force_exit()
    
    signal.signal(signal.SIGINT, signal_handler)
    try:
        signal.signal(signal.SIGTERM, signal_handler)
    except AttributeError:
        pass  # SIGTERM not available on Windows
    
    parser = argparse.ArgumentParser(
        description="Enhanced Codestral CLI - AI-powered coding assistant with function calling",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Enhanced Features:
  🤖 Natural language tool selection (like GitHub Copilot)
  🌊 Real-time streaming responses  
  🔧 Native function calling
  🔌 Hot-reloadable plugins
  
Examples:
  codestral-cli                                    # Interactive mode
  codestral-cli "review my code.py"               # Auto-tool selection
  codestral-cli "analyze main.py for bugs"       # Function calling
  
Interactive commands:
  /function-calling        - Manage enhanced features
  /explain <command>       - Explain shell commands
  /review <file>          - Review code files
  /commit                 - Generate commit messages
  /debug <error>          - Help debug errors
        """,
    )
    
    parser.add_argument("prompt", nargs="?", help="Prompt to send to Codestral (if not provided, enters interactive mode)")
    parser.add_argument("--max-tokens", type=int, help="Maximum tokens in response")
    parser.add_argument("--version", action="version", version="Enhanced Codestral CLI v2.1.0")
    
    args = parser.parse_args()

    try:
        # Use enhanced CLI with all new features
        cli = CodestralCLI()
        
        if args.prompt:
            # Single prompt mode with enhanced features
            print(f"🤖 Processing: {args.prompt}")
            
            # Try enhanced function calling first
            if hasattr(cli, 'use_function_calling') and cli.use_function_calling:
                try:
                    plan = cli.enhanced_agent.process_user_input(args.prompt, use_function_calling=True)
                    if plan['type'] == 'function_calls':
                        print(f"🔧 {plan.get('explanation', 'Executing tools automatically...')}")
                        result = cli.enhanced_agent.execute_plan(plan)
                        print(result)
                        return
                    elif plan['type'] == 'conversation':
                        print(f"💬 {plan.get('content', 'No response')}")
                        return
                except Exception as e:
                    print(f"🔧 Function calling unavailable, using standard mode: {e}")
            
            # Fallback to normal conversation
            cli._handle_conversation(args.prompt)
        else:
            # Interactive mode with all enhanced features
            cli.run_interactive()
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ CLI Error: {e}")
        print("🔄 Attempting basic fallback...")
        try:
            # Last resort fallback
            basic_cli = CodestralCLI()
            if args.prompt:
                basic_cli._handle_conversation(args.prompt)
            else:
                basic_cli.run_interactive()
        except Exception as fallback_e:
            print(f"❌ Fallback failed: {fallback_e}")
            force_exit()


if __name__ == "__main__":
    main()
