"""
Live terminal display with rich UI and streaming support
"""

import asyncio
from typing import AsyncGenerator, Optional, Dict, Any, Tuple, List

try:
    from rich.console import Console
    from rich.live import Live
    from rich.panel import Panel
    from rich.text import Text
    from rich.markdown import Markdown
    from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

from .formatter import ResponseFormatter
from ..core.async_client import StreamEvent


class LiveStreamDisplay:
    """Rich live terminal interface for streaming responses"""
    
    def __init__(self, use_rich: bool = True):
        self.use_rich = use_rich and RICH_AVAILABLE
        if self.use_rich:
            self.console = Console()
        else:
            self.console = None
    
    def print_banner(self, model: str):
        """Print startup banner"""
        if self.console:
            banner = Panel.fit(
                f"[bold cyan]🚀 Codestral CLI (Async Mode)[/bold cyan]\n"
                f"[dim]Model: {model} • Streaming: ON • Rich UI: ON[/dim]",
                border_style="cyan"
            )
            self.console.print(banner)
        else:
            print(f"🚀 Codestral CLI (Async Mode)")
            print(f"Model: {model} • Streaming: ON")
            print("-" * 50)
    
    def print_welcome(self):
        """Print welcome message"""
        if self.console:
            self.console.print("[dim]Type your message and press Enter. Use 'help' for commands, 'exit' to quit.[/dim]")
        else:
            print("Type your message and press Enter. Use 'help' for commands, 'exit' to quit.")
        print()
    
    def get_user_input(self) -> str:
        """Get user input with clean prompt (no duplication)"""
        try:
            if self.console:
                # Simple clean input
                return self.console.input("👤 You: ")
            else:
                # Standard input fallback
                return input("👤 You: ")
        except (KeyboardInterrupt, EOFError):
            # Let the caller handle interrupts
            raise
    
    async def stream_response(
        self, 
        event_stream: AsyncGenerator[StreamEvent, None],
        title: str = "🤖 Codestral"
    ) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Display AI response with live streaming updates
        
        Args:
            event_stream: Async generator yielding StreamEvent objects
            title: Display title for the response panel
            
        Returns:
            A tuple of (complete response text, list of tool calls)
        """
        full_response = ""
        tool_calls = []
        
        if self.console:
            # Rich live display with progress info
            with Live(console=self.console, refresh_per_second=10) as live:
                async for event in event_stream:
                    if event.event_type == 'content':
                        full_response += event.data
                    elif event.event_type == 'tool_call':
                        tool_calls.extend(event.data)

                    # Create status info
                    status = f"Tokens: {event.token_count} • Time: {event.delta_time:.1f}s"
                    
                    # Update live display
                    if full_response.strip():
                        # Try to render as markdown, fallback to text
                        try:
                            content = Markdown(full_response)
                        except Exception:
                            content = Text(full_response)
                    else:
                        content = Text("🤖 Thinking...", style="dim")
                    
                    display = Panel(
                        content,
                        title=f"[bold green]{title}[/bold green]",
                        subtitle=f"[dim]{status}[/dim]",
                        border_style="green"
                    )
                    live.update(display)
        else:
            # Fallback: simple streaming without rich
            print(f"{title}: ", end="", flush=True)
            async for event in event_stream:
                if event.event_type == 'content':
                    full_response += event.data
                    print(event.data, end="", flush=True)
                elif event.event_type == 'tool_call':
                    tool_calls.extend(event.data)
            print()  # New line at end
        
        return full_response, tool_calls
    
    async def show_thinking_indicator(
        self, 
        message: str = "🤖 Codestral thinking",
        duration: float = 1.0
    ):
        """Show a thinking indicator for brief operations"""
        if self.console:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                TimeElapsedColumn(),
                console=self.console,
                transient=True
            ) as progress:
                task = progress.add_task(description=message, total=None)
                await asyncio.sleep(duration)
        else:
            print(f"{message}...")
            await asyncio.sleep(duration)
    
    def print_error(self, title: str, message: str):
        """Print error message"""
        if self.console:
            # Handle multiline error messages
            if "\n" in message:
                lines = message.split("\n")
                self.console.print(f"[bold red]❌ {title}:[/bold red] {lines[0]}")
                for line in lines[1:]:
                    if line.strip():
                        self.console.print(f"   [dim]{line}[/dim]")
            else:
                self.console.print(f"[bold red]❌ {title}:[/bold red] {message}")
        else:
            print(f"❌ {title}: {message}")
    
    def print_success(self, message: str):
        """Print success message"""
        if self.console:
            self.console.print(f"[bold green]✅[/bold green] {message}")
        else:
            print(f"✅ {message}")
    
    def print_info(self, message: str):
        """Print info message"""
        if self.console:
            self.console.print(f"[bold blue]ℹ️[/bold blue]  {message}")
        else:
            print(f"ℹ️  {message}")
    
    def print_warning(self, message: str):
        """Print warning message"""
        if self.console:
            self.console.print(f"[bold yellow]⚠️[/bold yellow]  {message}")
        else:
            print(f"⚠️  {message}")
    
    def format_response_panel(self, response: str) -> str:
        """Format response for display (maintains compatibility)"""
        return ResponseFormatter.format_response(response)
    
    def print_help(self):
        """Print help information"""
        help_text = """
Available Commands:
  help     - Show this help message
  clear    - Clear conversation history  
  config   - Show current configuration
  exit     - Exit the application
  quit     - Exit the application
  bye      - Exit the application

Tool Commands:
  /explain <command>   - Explain shell commands
  /review <file>       - Review code files
  /commit              - Generate commit messages
  /debug <error>       - Help debug errors
  /suggest <task>      - Suggest commands for tasks
  /analyze <file>      - Analyze code structure
  /test <file>         - Generate unit tests
  /docs <code>         - Generate documentation
        """
        
        if self.console:
            self.console.print(Panel(help_text.strip(), title="[bold cyan]Help[/bold cyan]", border_style="cyan"))
        else:
            print(help_text)
    
    def show_config(self, config_info: Dict[str, Any]):
        """Display configuration information"""
        if self.console:
            config_text = "\n".join([f"{k}: {v}" for k, v in config_info.items()])
            self.console.print(Panel(config_text, title="[bold yellow]Configuration[/bold yellow]", border_style="yellow"))
        else:
            print("\n⚙️  Current Configuration:")
            print("-" * 40)
            for k, v in config_info.items():
                print(f"{k}: {v}")
            print()


# Backward compatibility - simple fallback display
class SimpleStreamDisplay:
    """Simple fallback display without rich dependencies"""
    
    def __init__(self):
        pass
    
    def print_banner(self, model: str):
        print(f"🚀 Codestral CLI (Async Mode)")
        print(f"Model: {model} • Streaming: ON")
        print("-" * 50)
    
    def print_welcome(self):
        print("Type your message and press Enter. Use 'help' for commands, 'exit' to quit.")
        print()
    
    def get_user_input(self) -> str:
        """Get user input with simple prompt (fallback)"""
        try:
            return input("👤 You: ")
        except (KeyboardInterrupt, EOFError):
            raise
    
    async def stream_response(
        self, 
        event_stream: AsyncGenerator[StreamEvent, None],
        title: str = "🤖 Codestral"
    ) -> Tuple[str, List[Dict[str, Any]]]:
        print(f"{title}: ", end="", flush=True)
        full_response = ""
        tool_calls = []
        async for event in event_stream:
            if event.event_type == 'content':
                full_response += event.data
                print(event.data, end="", flush=True)
            elif event.event_type == 'tool_call':
                tool_calls.extend(event.data)
        print()  # New line
        return full_response, tool_calls
    
    async def show_thinking_indicator(self, message: str = "Thinking", duration: float = 1.0):
        print(f"{message}...")
        await asyncio.sleep(duration)
    
    def print_error(self, title: str, message: str):
        print(f"❌ {title}: {message}")
    
    def print_success(self, message: str):
        print(f"✅ {message}")
    
    def print_info(self, message: str):
        print(f"ℹ️  {message}")
    
    def print_warning(self, message: str):
        print(f"⚠️  {message}")
    
    def print_help(self):
        print("""
Available Commands:
  help, clear, config, exit, quit, bye
  /explain, /suggest, /review, /analyze, /commit, /debug, /test, /docs
        """)
    
    def show_config(self, config_info: Dict[str, Any]):
        print("\n⚙️  Configuration:")
        for k, v in config_info.items():
            print(f"  {k}: {v}")
        print()
