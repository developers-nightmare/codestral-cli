"""
Example plugin demonstrating the plugin system
"""

import sys
import os
from typing import List

# Add parent directories to path to allow imports
current_dir = os.path.dirname(__file__)
parent_dir = os.path.dirname(current_dir)
grandparent_dir = os.path.dirname(parent_dir)
sys.path.insert(0, grandparent_dir)

from codestral_cli.core.plugin_system import SimplePlugin
from codestral_cli.tools.base import BaseTool


class ExampleTool(BaseTool):
    """Example tool for demonstration"""
    
    @property
    def name(self) -> str:
        return "example"
    
    @property
    def description(self) -> str:
        return "Example tool that demonstrates the plugin system"
    
    @property
    def aliases(self) -> List[str]:
        return ["demo", "sample"]
    
    def execute(self, args: List[str]) -> str:
        self.validate_args(args, min_args=0, max_args=1)
        
        message = args[0] if args else "Hello from plugin system!"
        
        return f"""🔌 Example Plugin Response:
        
Message: {message}
Plugin System: ✅ Working
Modular Architecture: ✅ Active
Auto Tool Selection: ✅ Available

This demonstrates the new modular plugin system where:
- Tools are loaded dynamically from plugins
- Each plugin is self-contained
- New features can be added without breaking existing code
- The AI can automatically select appropriate tools
"""


class ExamplePlugin(SimplePlugin):
    """Example plugin implementation"""
    
    def __init__(self):
        super().__init__()
        self.set_metadata(
            name="example_plugin",
            version="1.0.0",
            author="Codestral Team",
            description="Example plugin demonstrating the plugin system",
            tags=["example", "demo", "plugin-system"]
        )
        self.add_tool(ExampleTool)
    
    def initialize(self, client) -> bool:
        """Initialize the example plugin"""
        print("🔌 Example plugin initialized successfully!")
        return True
    
    def cleanup(self) -> None:
        """Cleanup when plugin is unloaded"""
        print("🔌 Example plugin cleaned up")
    
    def on_tool_executed(self, tool_name: str, args: List[str], result: str) -> None:
        """Hook called after tool execution"""
        if tool_name in ["example", "demo", "sample"]:
            print(f"📊 Example plugin hook: Tool '{tool_name}' executed with {len(args)} args")


# Plugin entry point - the plugin system will find this automatically
plugin = ExamplePlugin()