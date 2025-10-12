"""
Base tool system for extensible functionality
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Type
from ..core.client import CodestralClient
from ..core.exceptions import ValidationError


class BaseTool(ABC):
    """Base class for all Codestral CLI tools"""
    
    def __init__(self, client: CodestralClient):
        self.client = client
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name/identifier"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Tool description for help text"""
        pass
    
    @property
    def aliases(self) -> List[str]:
        """Alternative names for the tool"""
        return []
    
    @abstractmethod
    def execute(self, args: List[str]) -> str:
        """Execute the tool with given arguments"""
        pass
    
    def validate_args(self, args: List[str], min_args: int = 0, max_args: Optional[int] = None) -> None:
        """Validate argument count"""
        if len(args) < min_args:
            raise ValidationError(f"{self.name} requires at least {min_args} arguments")
        
        if max_args is not None and len(args) > max_args:
            raise ValidationError(f"{self.name} accepts at most {max_args} arguments")
    
    def get_help(self) -> str:
        """Get detailed help for this tool"""
        return f"{self.name}: {self.description}"


class ToolManager:
    """Manages and dispatches to available tools"""
    
    def __init__(self, client: CodestralClient):
        self.client = client
        self.tools: Dict[str, BaseTool] = {}
        self._register_default_tools()
    
    def _register_default_tools(self) -> None:
        """Register default tools"""
        from .code_tools import CodeAnalyzer, CodeReviewer, TestGenerator, DocGenerator
        from .git_tools import GitHelper, CommitMessageGenerator
        from .shell_tools import CommandExplainer, CommandSuggester
        from .debug_tools import ErrorDebugger
        
        default_tools = [
            CodeAnalyzer(self.client),
            CodeReviewer(self.client),
            TestGenerator(self.client),
            DocGenerator(self.client),
            GitHelper(self.client),
            CommitMessageGenerator(self.client),
            CommandExplainer(self.client),
            CommandSuggester(self.client),
            ErrorDebugger(self.client),
        ]
        
        for tool in default_tools:
            self.register_tool(tool)
    
    def register_tool(self, tool: BaseTool) -> None:
        """Register a new tool"""
        self.tools[tool.name] = tool
        
        # Register aliases
        for alias in tool.aliases:
            if alias not in self.tools:
                self.tools[alias] = tool
    
    def unregister_tool(self, name: str) -> None:
        """Unregister a tool by name"""
        if name in self.tools:
            tool = self.tools[name]
            # Remove all references (name and aliases)
            keys_to_remove = [k for k, v in self.tools.items() if v is tool]
            for key in keys_to_remove:
                del self.tools[key]
    
    def get_tool(self, name: str) -> Optional[BaseTool]:
        """Get tool by name or alias"""
        return self.tools.get(name)
    
    def list_tools(self) -> List[str]:
        """List all available tool names (excluding aliases)"""
        seen = set()
        tools = []
        for tool in self.tools.values():
            if tool.name not in seen:
                tools.append(tool.name)
                seen.add(tool.name)
        return sorted(tools)
    
    def execute_tool(self, command: str, args: List[str]) -> str:
        """Execute a tool command"""
        tool = self.get_tool(command)
        if not tool:
            available = ', '.join(self.list_tools())
            return f"❌ Unknown command '{command}'. Available: {available}"
        
        try:
            return tool.execute(args)
        except ValidationError as e:
            return f"❌ {str(e)}\n💡 Help: {tool.get_help()}"
        except Exception as e:
            return f"❌ Error executing {command}: {str(e)}"
    
    def get_help_text(self) -> str:
        """Get help text for all tools"""
        help_sections = []
        
        # Group tools by category
        categories = {
            "Code Tools": ["analyze", "review", "test", "docs"],
            "Git Tools": ["commit", "git"],
            "Shell Tools": ["explain", "suggest"],
            "Debug Tools": ["debug"],
        }
        
        for category, tool_names in categories.items():
            section_tools = []
            for name in tool_names:
                tool = self.get_tool(name)
                if tool:
                    aliases = f" ({', '.join(tool.aliases)})" if tool.aliases else ""
                    section_tools.append(f"  /{name}{aliases:<12} - {tool.description}")
            
            if section_tools:
                help_sections.append(f"\n🔧 {category}:\n" + "\n".join(section_tools))
        
        return "\n".join(help_sections)