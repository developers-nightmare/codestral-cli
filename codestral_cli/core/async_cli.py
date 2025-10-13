"""
Modern async CLI interface - Non-blocking, streaming, rich UI
"""

import asyncio
import signal
import sys
from typing import List, Optional, Dict, Any

from .async_client import AsyncCodestralClient
from .config import ConfigManager
from .exceptions import CodestralError, NetworkError, APIError
from ..ui.live_display import LiveStreamDisplay, SimpleStreamDisplay
from ..tools.base import ToolManager
from ..utils.conversation import ConversationManager


class AsyncCodestralCLI:
    """Modern async CLI with streaming and rich terminal support"""

    def __init__(
        self, 
        api_key: Optional[str] = None, 
        config: Optional[ConfigManager] = None,
        use_rich: bool = True
    ):
        try:
            self.config = config or ConfigManager()
            if api_key:
                self.config.set("api_key", api_key)

            # Initialize display based on rich availability
            if use_rich:
                try:
                    self.display = LiveStreamDisplay(use_rich=True)
                except ImportError:
                    self.display = SimpleStreamDisplay()
            else:
                self.display = SimpleStreamDisplay()

            # Note: We'll create the async client in the async context
            self.tool_manager = None  # Initialize later with async client
            self.conversation_manager = ConversationManager(
                max_history=self.config.conversation_history_limit
            )
            self.running = True

        except CodestralError as e:
            print(f"❌ Initialization failed: {e}")
            sys.exit(1)

    def setup_signal_handlers(self):
        """Handle Ctrl+C and other signals gracefully in async environment"""
        def signal_handler(sig, frame):
            print("\n👋 Goodbye!")
            self.running = False
            # Set a flag to break out of input loops
            import sys
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    async def run_interactive(self) -> None:
        """Run in interactive mode with async streaming"""
        self.setup_signal_handlers()
        self.display.print_banner(self.config.model)
        self.display.print_welcome()

        try:
            async with AsyncCodestralClient(self.config) as client:
                # Initialize tool manager with async client
                self.tool_manager = ToolManager(client)
                
                # Clear any persistent conversation history to start fresh
                self.conversation_manager.clear_conversation()

                while self.running:
                    try:
                        # Get user input in a non-blocking way
                        user_input = await asyncio.to_thread(
                            self.display.get_user_input
                        )
                        
                        if not user_input.strip():
                            continue
                        
                        # Handle exit commands
                        if user_input.lower() in ["exit", "quit", "bye", "q"]:
                            print("👋 Goodbye!")
                            self.running = False
                            break
                        
                        # Handle special commands
                        if user_input.lower() == "help":
                            self.display.print_help()
                            continue
                        
                        if user_input.lower() == "clear":
                            self.conversation_manager.clear_conversation()
                            self.display.print_success("Conversation cleared!")
                            continue
                        
                        if user_input.lower() == "config":
                            await self._show_config(client)
                            continue
                        
                        # Handle tool commands
                        if user_input.startswith("/"):
                            command = user_input[1:].strip()
                            if command == "help":
                                self.display.print_help()
                                continue
                            await self._handle_tool_command(user_input)
                            continue
                        
                        # Regular conversation with streaming
                        await self._handle_conversation_async(user_input, client)
                        
                    except KeyboardInterrupt:
                        print("\n👋 Goodbye!")
                        self.running = False
                        break
                    except EOFError:
                        print("\n👋 Goodbye!")
                        self.running = False
                        break
                    except Exception as e:
                        self.display.print_error("Unexpected error", str(e))
        
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
        except Exception as e:
            self.display.print_error("Fatal error", str(e))

    async def run_single_prompt(
        self, 
        prompt: str, 
        max_tokens: Optional[int] = None
    ) -> None:
        """Handle single prompt mode with streaming"""
        self.display.print_banner(self.config.model)
        
        print(f"👤 {prompt}")
        print("-" * 60)
        
        async with AsyncCodestralClient(self.config) as client:
            try:
                messages = [{"role": "user", "content": prompt}]
                
                # Stream the response
                token_stream = client.chat_completion_stream(
                    messages, 
                    max_tokens=max_tokens
                )
                
                response = await self.display.stream_response(token_stream)
                print()  # Extra spacing
                
            except Exception as e:
                self.display.print_error("Failed to get response", str(e))

    async def run_code_mode(self, prompt: str) -> None:
        """Handle enhanced coding mode with streaming"""
        self.display.print_banner(self.config.model)
        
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
        print("-" * 60)
        
        async with AsyncCodestralClient(self.config) as client:
            try:
                token_stream = client.chat_completion_stream(
                    messages, 
                    max_tokens=2500
                )
                
                response = await self.display.stream_response(token_stream)
                print()  # Extra spacing
                
            except Exception as e:
                self.display.print_error("Failed to get response", str(e))

    async def _handle_tool_command(self, user_input: str) -> None:
        """Handle tool commands starting with /"""
        parts = user_input[1:].split()  # Remove the leading /
        if not parts:
            self.display.print_error("Empty command", "Type 'help' for available commands")
            return
        
        command = parts[0]
        args = parts[1:] if len(parts) > 1 else []
        
        try:
            await self.display.show_thinking_indicator(f"🔧 Running {command}")
            
            # Note: Current tool manager is sync, but we run it in a thread
            result = await asyncio.to_thread(
                self.tool_manager.execute_tool, command, args
            )
            
            print(result)
            
        except Exception as e:
            self.display.print_error("Tool execution failed", str(e))

    async def _handle_conversation_async(
        self, 
        user_input: str, 
        client: AsyncCodestralClient
    ) -> None:
        """Handle regular conversational input with async streaming"""
        # Add user message to conversation
        self.conversation_manager.add_message("user", user_input)
        
        # Get conversation context
        messages = self.conversation_manager.get_conversation()
        
        # Add a simple system message if this is the first interaction
        if len(messages) == 1:
            system_msg = {
                "role": "system", 
                "content": "You are Codestral, a helpful AI coding assistant. Respond naturally and helpfully to user questions about programming, code, and development."
            }
            messages.insert(0, system_msg)
        
        try:
            # Get streaming response
            token_stream = client.chat_completion_stream(messages)
            
            # Display streaming response
            response = await self.display.stream_response(token_stream)
            
            # Add AI response to conversation
            self.conversation_manager.add_message("assistant", response)
            
            print()  # Extra line for readability
            
        except NetworkError as e:
            self.display.print_error("Network issue", str(e))
        except APIError as e:
            if hasattr(e, 'status_code'):
                if e.status_code == 401:
                    self.display.print_error("Authentication", "Invalid API key. Please check your MISTRAL_API_KEY.")
                elif e.status_code == 429:
                    self.display.print_error("Rate limit", "Rate limit exceeded. Please wait and try again.")
                else:
                    self.display.print_error("API error", f"({e.status_code}) {str(e)}")
            else:
                self.display.print_error("API error", str(e))
        except Exception as e:
            self.display.print_error("Unexpected error", str(e))

    async def _show_config(self, client: AsyncCodestralClient) -> None:
        """Display current configuration"""
        config_info = {
            "Model": self.config.model,
            "Base URL": self.config.base_url,
            "Max Tokens": self.config.max_tokens,
            "Temperature": self.config.temperature,
            "Timeout": f"{self.config.timeout}s",
            "Show Loader": self.config.show_loader,
            "History Limit": self.config.conversation_history_limit,
            "API Key": "✅ Set" if self.config.api_key else "❌ Not set",
            "Mode": "Async Streaming",
        }
        
        # Add model info from client
        model_info = client.get_model_info()
        config_info["Async Support"] = "✅ Enabled" if model_info.get("async") else "❌ Disabled"
        
        self.display.show_config(config_info)
        
        # Show conversation stats
        summary = self.conversation_manager.get_conversation_summary()
        if summary["total_messages"] > 0:
            self.display.print_info(
                f"Conversation: {summary['user_messages']} user, {summary['assistant_messages']} assistant messages"
            )


# Async main functions
async def run_async_cli(
    prompt: Optional[str] = None,
    max_tokens: Optional[int] = None
):
    """Run the async CLI - simplified interface with proper exit handling"""
    try:
        config = ConfigManager()
        cli = AsyncCodestralCLI(config=config, use_rich=True)
        
        if prompt:
            await cli.run_single_prompt(prompt, max_tokens)
        else:
            await cli.run_interactive()
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        sys.exit(0)
    except EOFError:
        print("\n👋 Goodbye!")
        sys.exit(0)  
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)