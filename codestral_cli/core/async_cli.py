"""
Modern async CLI interface - Non-blocking, streaming, rich UI
"""

import asyncio
import signal
import sys
import json
from typing import List, Optional, Dict, Any

from .async_client import AsyncCodestralClient, StreamEvent
from .config import ConfigManager
from .exceptions import CodestralError, NetworkError, APIError, ValidationError
from ..ui.live_display import LiveStreamDisplay, SimpleStreamDisplay
from ..tools.base import ToolManager
from ..utils.conversation import ConversationManager
from ..utils.memory_manager import HybridMemoryManager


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

            # Initialize memory manager
            self.memory_manager = HybridMemoryManager(
                max_context_tokens=self.config.max_tokens,
                sliding_window_size=self.config.conversation_history_limit
            )

            # Note: We'll create the async client and tool manager in the async context
            self.tool_manager = None  # Initialize later with async client
            self.conversation_manager = ConversationManager(
                max_history=self.config.conversation_history_limit
            )
            self.running = True

        except CodestralError as e:
            print(f"❌ Initialization failed: {e}")
            sys.exit(1)

    def setup_signal_handlers(self):
        """Handle Ctrl+C and other signals with IMMEDIATE exit"""
        def emergency_handler(sig, frame):
            print(f"\n\n🛑 IMMEDIATE EXIT (Signal {sig})")
            import os
            os._exit(0)  # FORCE EXIT IMMEDIATELY
        
        import signal as sig_module
        # Setup IMMEDIATE exit handlers
        sig_module.signal(sig_module.SIGINT, emergency_handler)
        sig_module.signal(sig_module.SIGTERM, emergency_handler)
        
        # Additional signals
        try:
            sig_module.signal(sig_module.SIGQUIT, emergency_handler)
        except AttributeError:
            pass  # Not available on all systems

    async def run_interactive(self) -> None:
        """Run in interactive mode with async streaming"""
        self.setup_signal_handlers()
        self.display.print_banner(self.config.model)
        self.display.print_welcome()

        try:
            async with AsyncCodestralClient(self.config) as client:
                # Initialize tool manager with sync client (temporary compatibility fix)
                if not self.tool_manager:
                    from .client import CodestralClient
                    sync_client = CodestralClient(config=self.config)
                    self.tool_manager = ToolManager(sync_client)
                
                # Clear any persistent conversation history to start fresh
                self.conversation_manager.clear_conversation()
                self.memory_manager.clear_memory('recent')

                while self.running:
                    try:
                        # Get user input without timeout to prevent prompt duplication
                        try:
                            user_input = await asyncio.to_thread(self.display.get_user_input)
                        except (KeyboardInterrupt, EOFError):
                            print("\n🛑 Input interrupt")
                            try:
                                import os
                                os._exit(0)
                            except:
                                import sys
                                sys.exit(0)
                        
                        # Handle empty input - be more thorough
                        if not user_input or not user_input.strip():
                            continue
                        
                        # Additional validation for minimal/problematic inputs
                        cleaned_input = user_input.strip()
                        if len(cleaned_input) < 1:
                            continue
                        
                        # Skip if input is only punctuation or whitespace
                        if not any(c.isalnum() for c in cleaned_input):
                            print("⚠️  Please provide a meaningful message.")
                            continue
                        
                        # Handle exit commands
                        if user_input.lower() in ["exit", "quit", "bye", "q"]:
                            print("👋 Goodbye!")
                            try:
                                import os
                                os._exit(0)
                            except:
                                import sys
                                sys.exit(0)
                        
                        # Handle special commands
                        if user_input.lower() == "help":
                            self.display.print_help()
                            continue
                        
                        if user_input.lower() == "clear":
                            self.conversation_manager.clear_conversation()
                            self.memory_manager.clear_memory('recent')
                            self.display.print_success("Conversation and memory cleared!")
                            continue
                        
                        if user_input.lower() == "config":
                            await self._show_config(client)
                            continue
                            
                        if user_input.lower() == "memory":
                            await self._show_memory_stats()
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
                        print("\n\n👋 Goodbye! (Ctrl+C)")
                        self.running = False
                        break
                    except EOFError:
                        print("\n\n👋 Goodbye! (EOF)")
                        self.running = False
                        break
                    except asyncio.CancelledError:
                        print("\n\n👋 Goodbye! (Cancelled)")
                        self.running = False
                        break
                    except Exception as e:
                        self.display.print_error("Unexpected error", str(e))
                        # Don't break on other errors, continue running
        
        except KeyboardInterrupt:
            print("\n\n🛑 Keyboard interrupt received!")
            self.running = False
        except Exception as e:
            self.display.print_error("Fatal error", str(e))
        finally:
            # Ensure we exit cleanly
            self.running = False
            print("🔄 Shutting down...")
            
            # Force exit to prevent hanging
            import threading
            import time
            import os
            
            def emergency_exit():
                time.sleep(1.0)  # Give time for cleanup
                print("💥 Force exit")
                os._exit(0)
            
            threading.Thread(target=emergency_exit, daemon=True).start()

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
                
                response, _ = await self.display.stream_response(token_stream)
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
                
                response, _ = await self.display.stream_response(token_stream)
                print()  # Extra spacing
                
            except Exception as e:
                self.display.print_error("Failed to get response", str(e))

    async def _handle_tool_command(self, user_input: str) -> None:
        """Handle tool commands starting with /"""
        parts = user_input[1:].split()  # Remove the leading /
        if not parts:
            self.display.print_error("Empty command", "Type '/help' for available commands")
            return
        
        command = parts[0]
        args = parts[1:] if len(parts) > 1 else []
        
        # Handle help command locally
        if command == "help":
            if self.tool_manager:
                help_text = self.tool_manager.get_help_text()
                print("\n📚 Available Tools:")
                print(help_text)
                print("\n💡 Note: Tools require a valid MISTRAL_API_KEY to function")
            else:
                print("❌ Tool manager not initialized")
            return
        
        # Check if we have a valid API key before executing tools
        if not self.config.api_key or self.config.api_key.startswith("test-"):
            self.display.print_error(
                "API Key Required", 
                f"Tool '{command}' requires a valid Mistral API key.\n" +
                "Set: export MISTRAL_API_KEY='your-key'\n" +
                "Get key from: https://console.mistral.ai/"
            )
            return
        
        try:
            await self.display.show_thinking_indicator(f"🔧 Running {command}")
            
            # Execute tool in thread to avoid blocking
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
        """Handle regular conversational input with async streaming and memory management"""
        # Validate input before adding to conversation
        try:
            # Use the same validation as the API client
            client._validate_messages([{"role": "user", "content": user_input}])
        except ValidationError as e:
            # Handle validation errors with user-friendly messages
            if any(phrase in str(e) for phrase in ["cannot be empty", "too short", "must contain at least"]):
                self.display.print_error("Input validation", "Please provide a meaningful message with at least some text or numbers.")
            else:
                self.display.print_error("Input validation", str(e))
            return  # Don't add invalid message to conversation or send to API
        
        # Add to memory manager
        self.memory_manager.add_message("user", user_input)
        
        # Also add to conversation manager for compatibility
        self.conversation_manager.add_message("user", user_input)
        
        await self._get_ai_response_async(client, user_input)

    async def _get_ai_response_async(self, client: AsyncCodestralClient, query: str = ""):
        """Get AI response with optimized context using hybrid memory"""
        
        # Get optimized context using memory manager
        context_messages = self.memory_manager.get_relevant_context(
            query, 
            max_tokens=self.config.max_tokens // 2  # Reserve half for response
        )
        
        # Fallback to conversation manager if memory manager fails
        if not context_messages:
            context_messages = self.conversation_manager.get_conversation()
        
        # Ensure messages are in correct format and compressed if needed
        optimized_messages = self.memory_manager.compress_context(
            context_messages, 
            target_tokens=self.config.max_tokens // 2
        )
        
        # Clean messages for API - keep only role and content
        api_messages = []
        for msg in optimized_messages:
            clean_msg = {
                "role": msg.get("role"),
                "content": msg.get("content", "")
            }
            # Skip messages with invalid role or empty content
            if clean_msg["role"] in ["user", "assistant", "system"] and clean_msg["content"].strip():
                api_messages.append(clean_msg)
        
        if not api_messages:
            self.display.print_error("No valid messages", "No valid messages to send to API")
            return
        
        try:
            tools = self.tool_manager.get_all_tools_schema() if self.config.enable_autonomous_tools else None
            
            event_stream = client.chat_completion_stream(api_messages, tools=tools)
            
            response_content, tool_calls = await self.display.stream_response(event_stream)
            
            # Add response to both managers
            self.memory_manager.add_message("assistant", response_content, {
                'tool_calls': tool_calls,
                'query': query,
                'context_tokens': sum(len(msg.get('content', '')) // 4 for msg in optimized_messages)
            })
            self.conversation_manager.add_message("assistant", response_content, tool_calls=tool_calls)

            if tool_calls:
                await self._execute_tool_calls(client, tool_calls)
            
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

    async def _execute_tool_calls(self, client: AsyncCodestralClient, tool_calls: List[Dict[str, Any]]) -> None:
        for tool_call in tool_calls:
            tool_name = tool_call["function"]["name"]
            tool_args = json.loads(tool_call["function"]["arguments"])
            
            await self.display.show_thinking_indicator(f"🔧 Running {tool_name}")
            
            result = await asyncio.to_thread(
                self.tool_manager.execute_tool, tool_name, list(tool_args.values())
            )
            
            self.conversation_manager.add_message("tool", result, tool_call_id=tool_call["id"])

        await self._get_ai_response_async(client)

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
            "Autonomous Tools": "✅ Enabled" if self.config.enable_autonomous_tools else "❌ Disabled",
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
    
    async def _show_memory_stats(self):
        """Show memory system statistics"""
        stats = self.memory_manager.get_memory_stats()
        
        memory_info = {
            "Memory System": "🧠 Hybrid (Sliding Window + Vector)",
            "Recent Messages": stats['recent_messages_count'],
            "Total Messages": stats['total_messages'],
            "Vector Retrievals": stats['vector_retrievals'],
            "Context Compressions": stats['context_compressions'],
            "Vector Memory": "✅ Enabled" if stats['vector_memory_enabled'] else "❌ Disabled",
            "Max Context Tokens": stats['max_context_tokens'],
            "Sliding Window Size": stats['sliding_window_size']
        }
        
        if stats['vector_memory_enabled']:
            memory_info.update({
                "Conversation Memory": stats.get('conversation_memory_count', 0),
                "Code Memory": stats.get('code_memory_count', 0),
                "File Memory": stats.get('file_memory_count', 0)
            })
        
        self.display.show_config(memory_info)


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
