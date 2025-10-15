"""
Base tool system for extensible functionality with Codestral integration
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Type
from ..core.client import CodestralClient
from ..core.exceptions import ValidationError


class BaseTool(ABC):
    """Base class for all Codestral CLI tools with enhanced schema support"""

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
    def arguments(self) -> List[Dict[str, Any]]:
        """Arguments for the tool in JSON schema format"""
        return []

    @property
    def aliases(self) -> List[str]:
        """Alternative names for the tool"""
        return []

    @abstractmethod
    def execute(self, args: List[str]) -> str:
        """Execute the tool with given arguments"""
        pass

    def validate_args(
        self,
        args: List[str],
        min_args: int = 0,
        max_args: Optional[int] = None,
    ) -> None:
        """Validate argument count"""
        if len(args) < min_args:
            raise ValidationError(f"{self.name} requires at least {min_args} arguments")

        if max_args is not None and len(args) > max_args:
            raise ValidationError(f"{self.name} accepts at most {max_args} arguments")

    def get_help(self) -> str:
        """Get detailed help for this tool"""
        return f"{self.name}: {self.description}"

    def to_json_schema(self) -> Dict[str, Any]:
        """Convert tool to a JSON schema for function calling"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        arg["name"]:
                            {
                                "type": arg["type"],
                                "description": arg["description"],
                            }
                        for arg in self.arguments
                    },
                    "required": [arg["name"] for arg in self.arguments if arg.get("required")],
                },
            },
        }
    
    def to_codestral_schema(self) -> Dict[str, Any]:
        """Convert tool to Codestral-compatible function calling schema"""
        properties = {}
        required = []
        
        # If tool defines arguments, use them
        if self.arguments:
            for arg in self.arguments:
                arg_name = arg.get("name", "")
                if arg_name:
                    properties[arg_name] = {
                        "type": self._map_type_to_json_schema(arg.get("type", "string")),
                        "description": arg.get("description", f"Parameter {arg_name}")
                    }
                    if arg.get("required", False):
                        required.append(arg_name)
        else:
            # Auto-generate properties based on tool type
            properties = self._get_auto_properties()
            
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required
                }
            }
        }
    
    def _map_type_to_json_schema(self, type_str: str) -> str:
        """Map Python types to JSON Schema types"""
        type_mapping = {
            "str": "string",
            "string": "string", 
            "int": "number",
            "integer": "number",
            "float": "number",
            "bool": "boolean",
            "boolean": "boolean",
            "list": "array",
            "dict": "object"
        }
        return type_mapping.get(type_str.lower(), "string")
    
    def _get_auto_properties(self) -> Dict[str, Any]:
        """Auto-generate properties based on tool name and type"""
        tool_name = self.name.lower()
        
        # File-based tools
        if tool_name in ['analyze', 'review', 'test', 'docs']:
            return {
                "file_path": {
                    "type": "string",
                    "description": f"Path to the file to {tool_name}"
                }
            }
        
        # Debug tools
        elif tool_name == 'debug':
            return {
                "error_message": {
                    "type": "string",
                    "description": "Error message or exception to debug"
                },
                "context": {
                    "type": "string", 
                    "description": "Additional context about the error (optional)"
                }
            }
        
        # Command tools
        elif tool_name in ['explain', 'suggest']:
            return {
                "command": {
                    "type": "string",
                    "description": "Command or task to explain/suggest"
                }
            }
        
        # Git tools
        elif tool_name in ['commit', 'git']:
            return {
                "message": {
                    "type": "string",
                    "description": "Commit message or git operation details (optional)"
                }
            }
        
        # Default
        else:
            return {
                "input": {
                    "type": "string",
                    "description": f"Input for the {tool_name} tool"
                }
            }


class ToolManager:
    """Manages and dispatches to available tools with enhanced Codestral support"""

    def __init__(self, client: CodestralClient):
        self.client = client
        self.tools: Dict[str, BaseTool] = {}
        self._register_default_tools()

    def _register_default_tools(self) -> None:
        """Register default tools"""
        from .code_tools import (CodeAnalyzer, CodeReviewer, TestGenerator, 
                                DocGenerator, SmartFileSearch, LargeFileAnalyzer)
        from .git_tools import GitHelper, CommitMessageGenerator
        from .shell_tools import CommandExplainer, CommandSuggester
        from .debug_tools import ErrorDebugger
        from .directory_tools import DirectoryAnalyzer, PythonFileFinder

        default_tools = [
            CodeAnalyzer(self.client),
            CodeReviewer(self.client),
            TestGenerator(self.client),
            DocGenerator(self.client),
            SmartFileSearch(self.client),
            LargeFileAnalyzer(self.client),
            GitHelper(self.client),
            CommitMessageGenerator(self.client),
            CommandExplainer(self.client),
            CommandSuggester(self.client),
            ErrorDebugger(self.client),
            DirectoryAnalyzer(self.client),
            PythonFileFinder(self.client),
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

    def get_all_tools_schema(self) -> List[Dict[str, Any]]:
        """Get JSON schema for all registered tools"""
        seen = set()
        schema_list = []
        for tool in self.tools.values():
            if tool.name not in seen:
                schema_list.append(tool.to_json_schema())
                seen.add(tool.name)
        return schema_list

    def get_codestral_tools_schema(self) -> List[Dict[str, Any]]:
        """Get Codestral-compatible function calling schema for all tools"""
        seen = set()
        schema_list = []
        for tool in self.tools.values():
            if tool.name not in seen:
                try:
                    schema = tool.to_codestral_schema()
                    if schema:
                        schema_list.append(schema)
                    seen.add(tool.name)
                except Exception as e:
                    print(f"Warning: Could not generate schema for {tool.name}: {e}")
        return schema_list

    def execute_tool(self, command: str, args: List[str]) -> str:
        """Execute a tool command"""
        tool = self.get_tool(command)
        if not tool:
            available = ", ".join(self.list_tools())
            return f"❌ Unknown command '{command}'. Available: {available}"

        try:
            return tool.execute(args)
        except ValidationError as e:
            return f"❌ {str(e)}\n💡 Help: {tool.get_help()}"
        except Exception as e:
            return f"❌ Error executing {command}: {str(e)}"

    def execute_function_call(self, function_name: str, arguments: Dict[str, Any]) -> str:
        """Execute a function call from Codestral with structured arguments"""
        tool = self.get_tool(function_name)
        if not tool:
            return f"❌ Function '{function_name}' not found"

        try:
            # Convert arguments dict to args list
            args = self._convert_function_args_to_list(arguments, tool)
            return tool.execute(args)
        except Exception as e:
            return f"❌ Error executing function {function_name}: {str(e)}"

    def _convert_function_args_to_list(self, arguments: Dict[str, Any], tool: BaseTool) -> List[str]:
        """Convert function calling arguments to tool args list"""
        args = []
        
        # Handle common argument patterns
        if "file_path" in arguments and arguments["file_path"]:
            args.append(str(arguments["file_path"]))
        elif "command" in arguments and arguments["command"]:
            args.append(str(arguments["command"]))
        elif "error_message" in arguments and arguments["error_message"]:
            args.append(str(arguments["error_message"]))
            if "context" in arguments and arguments["context"]:
                args.append(str(arguments["context"]))
        elif "input" in arguments and arguments["input"]:
            args.append(str(arguments["input"]))
        elif "message" in arguments and arguments["message"]:
            args.append(str(arguments["message"]))
        else:
            # Fallback: add all non-empty values in sorted key order
            for key in sorted(arguments.keys()):
                value = arguments[key]
                if value is not None and str(value).strip():
                    args.append(str(value))
        
        return args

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