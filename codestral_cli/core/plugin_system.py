"""
Plugin System for Codestral CLI - Modular, extensible tool architecture
"""

import os
import sys
import importlib
import importlib.util
import inspect
from pathlib import Path
from typing import Dict, List, Any, Optional, Type, Callable
from abc import ABC, abstractmethod

from ..tools.base import BaseTool
from ..core.client import CodestralClient
from ..core.exceptions import ValidationError


class PluginMetadata:
    """Metadata for a plugin"""
    
    def __init__(
        self,
        name: str,
        version: str,
        author: str,
        description: str,
        dependencies: List[str] = None,
        tags: List[str] = None
    ):
        self.name = name
        self.version = version
        self.author = author
        self.description = description
        self.dependencies = dependencies or []
        self.tags = tags or []
        
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'version': self.version,
            'author': self.author,
            'description': self.description,
            'dependencies': self.dependencies,
            'tags': self.tags
        }


class PluginInterface(ABC):
    """Interface that all plugins must implement"""
    
    @abstractmethod
    def get_metadata(self) -> PluginMetadata:
        """Return plugin metadata"""
        pass
    
    @abstractmethod
    def get_tools(self) -> List[Type[BaseTool]]:
        """Return list of tool classes provided by this plugin"""
        pass
    
    @abstractmethod
    def initialize(self, client: CodestralClient) -> bool:
        """Initialize the plugin. Return True if successful"""
        pass
    
    @abstractmethod
    def cleanup(self) -> None:
        """Cleanup resources when plugin is unloaded"""
        pass
    
    def on_tool_executed(self, tool_name: str, args: List[str], result: str) -> None:
        """Hook called after a tool from this plugin is executed"""
        pass
    
    def get_configuration_schema(self) -> Dict[str, Any]:
        """Return JSON schema for plugin configuration"""
        return {}


class PluginLoader:
    """Loads and manages plugins"""
    
    def __init__(self, plugin_directories: List[str] = None):
        self.plugin_directories = plugin_directories or []
        self.loaded_plugins: Dict[str, PluginInterface] = {}
        self._add_default_directories()
    
    def _add_default_directories(self):
        """Add default plugin directories"""
        # Add built-in plugins directory
        current_dir = Path(__file__).parent.parent
        builtin_plugins_dir = current_dir / "plugins"
        if builtin_plugins_dir.exists():
            self.plugin_directories.append(str(builtin_plugins_dir))
        
        # Add user plugins directory
        home_plugins_dir = Path.home() / ".codestral-cli" / "plugins"
        if home_plugins_dir.exists():
            self.plugin_directories.append(str(home_plugins_dir))
    
    def scan_for_plugins(self) -> List[str]:
        """Scan plugin directories for available plugins"""
        found_plugins = []
        
        for directory in self.plugin_directories:
            if not os.path.exists(directory):
                continue
                
            for item in os.listdir(directory):
                item_path = os.path.join(directory, item)
                
                # Check for Python files
                if item.endswith('.py') and not item.startswith('_'):
                    found_plugins.append(os.path.join(directory, item))
                
                # Check for plugin directories with __init__.py
                elif os.path.isdir(item_path):
                    init_file = os.path.join(item_path, '__init__.py')
                    if os.path.exists(init_file):
                        found_plugins.append(item_path)
        
        return found_plugins
    
    def load_plugin(self, plugin_path: str, client: CodestralClient) -> Optional[PluginInterface]:
        """Load a single plugin"""
        try:
            # Add plugin directory to Python path
            plugin_dir = os.path.dirname(plugin_path)
            if plugin_dir not in sys.path:
                sys.path.insert(0, plugin_dir)
            
            # Determine module name
            if os.path.isfile(plugin_path):
                module_name = os.path.splitext(os.path.basename(plugin_path))[0]
            else:
                module_name = os.path.basename(plugin_path)
            
            # Import the module
            spec = importlib.util.spec_from_file_location(module_name, plugin_path)
            if spec is None or spec.loader is None:
                return None
                
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Find plugin class
            plugin_class = self._find_plugin_class(module)
            if not plugin_class:
                return None
            
            # Create plugin instance
            plugin = plugin_class()
            
            # Initialize plugin
            if plugin.initialize(client):
                metadata = plugin.get_metadata()
                self.loaded_plugins[metadata.name] = plugin
                return plugin
            
        except Exception as e:
            print(f"Failed to load plugin {plugin_path}: {e}")
        
        return None
    
    def _find_plugin_class(self, module) -> Optional[Type[PluginInterface]]:
        """Find the plugin class in a module"""
        for name, obj in inspect.getmembers(module):
            if (inspect.isclass(obj) and 
                issubclass(obj, PluginInterface) and 
                obj != PluginInterface):
                return obj
        return None
    
    def unload_plugin(self, plugin_name: str) -> bool:
        """Unload a plugin"""
        if plugin_name in self.loaded_plugins:
            plugin = self.loaded_plugins[plugin_name]
            plugin.cleanup()
            del self.loaded_plugins[plugin_name]
            return True
        return False
    
    def get_plugin(self, name: str) -> Optional[PluginInterface]:
        """Get a loaded plugin by name"""
        return self.loaded_plugins.get(name)
    
    def list_loaded_plugins(self) -> List[str]:
        """Get list of loaded plugin names"""
        return list(self.loaded_plugins.keys())


class PluginManager:
    """Manages the entire plugin system"""
    
    def __init__(self, client: CodestralClient, plugin_directories: List[str] = None):
        self.client = client
        self.loader = PluginLoader(plugin_directories)
        self.tool_registry: Dict[str, BaseTool] = {}
        self.plugin_hooks: Dict[str, List[Callable]] = {}
    
    def initialize(self) -> None:
        """Initialize the plugin system"""
        self.load_all_plugins()
    
    def load_all_plugins(self) -> None:
        """Load all available plugins"""
        plugin_paths = self.loader.scan_for_plugins()
        
        for plugin_path in plugin_paths:
            plugin = self.loader.load_plugin(plugin_path, self.client)
            if plugin:
                self._register_plugin_tools(plugin)
    
    def _register_plugin_tools(self, plugin: PluginInterface) -> None:
        """Register tools from a plugin"""
        try:
            tool_classes = plugin.get_tools()
            
            for tool_class in tool_classes:
                if not issubclass(tool_class, BaseTool):
                    continue
                
                # Create tool instance
                tool = tool_class(self.client)
                
                # Register tool
                self.tool_registry[tool.name] = tool
                
                # Register aliases
                for alias in tool.aliases:
                    if alias not in self.tool_registry:
                        self.tool_registry[alias] = tool
                        
        except Exception as e:
            metadata = plugin.get_metadata()
            print(f"Failed to register tools from plugin {metadata.name}: {e}")
    
    def get_tool(self, name: str) -> Optional[BaseTool]:
        """Get a tool by name"""
        return self.tool_registry.get(name)
    
    def list_tools(self) -> List[str]:
        """List all available tools"""
        seen = set()
        tools = []
        for tool in self.tool_registry.values():
            if tool.name not in seen:
                tools.append(tool.name)
                seen.add(tool.name)
        return sorted(tools)
    
    def execute_tool(self, tool_name: str, args: List[str]) -> str:
        """Execute a tool and trigger hooks"""
        tool = self.get_tool(tool_name)
        if not tool:
            return f"❌ Unknown tool '{tool_name}'"
        
        try:
            # Execute tool
            result = tool.execute(args)
            
            # Trigger plugin hooks
            self._trigger_hooks('tool_executed', tool_name, args, result)
            
            return result
            
        except Exception as e:
            return f"❌ Error executing {tool_name}: {str(e)}"
    
    def _trigger_hooks(self, hook_name: str, *args, **kwargs) -> None:
        """Trigger plugin hooks"""
        for plugin in self.loader.loaded_plugins.values():
            try:
                if hook_name == 'tool_executed':
                    plugin.on_tool_executed(*args)
            except Exception as e:
                metadata = plugin.get_metadata()
                print(f"Hook error in plugin {metadata.name}: {e}")
    
    def reload_plugin(self, plugin_name: str) -> bool:
        """Reload a plugin"""
        # Find plugin path
        plugin_paths = self.loader.scan_for_plugins()
        
        # Unload current plugin
        if plugin_name in self.loader.loaded_plugins:
            self.unload_plugin(plugin_name)
        
        # Reload plugin
        for plugin_path in plugin_paths:
            plugin = self.loader.load_plugin(plugin_path, self.client)
            if plugin and plugin.get_metadata().name == plugin_name:
                self._register_plugin_tools(plugin)
                return True
        
        return False
    
    def unload_plugin(self, plugin_name: str) -> bool:
        """Unload a plugin and its tools"""
        plugin = self.loader.get_plugin(plugin_name)
        if not plugin:
            return False
        
        # Remove tools from registry
        tools_to_remove = []
        for name, tool in self.tool_registry.items():
            # Check if tool belongs to this plugin (simple heuristic)
            tool_class_module = tool.__class__.__module__
            if plugin_name.lower() in tool_class_module.lower():
                tools_to_remove.append(name)
        
        for tool_name in tools_to_remove:
            del self.tool_registry[tool_name]
        
        # Unload plugin
        return self.loader.unload_plugin(plugin_name)
    
    def get_plugin_info(self, plugin_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a plugin"""
        plugin = self.loader.get_plugin(plugin_name)
        if plugin:
            metadata = plugin.get_metadata()
            return metadata.to_dict()
        return None
    
    def list_plugins(self) -> List[Dict[str, Any]]:
        """List all loaded plugins with their metadata"""
        plugins_info = []
        for plugin in self.loader.loaded_plugins.values():
            metadata = plugin.get_metadata()
            plugins_info.append(metadata.to_dict())
        return plugins_info


class SimplePlugin(PluginInterface):
    """
    Simple base class for creating plugins easily
    Developers can inherit from this instead of PluginInterface
    """
    
    def __init__(self):
        self._metadata = None
        self._tools = []
    
    def set_metadata(self, name: str, version: str, author: str, description: str, **kwargs):
        """Set plugin metadata"""
        self._metadata = PluginMetadata(name, version, author, description, **kwargs)
    
    def add_tool(self, tool_class: Type[BaseTool]):
        """Add a tool class to this plugin"""
        self._tools.append(tool_class)
    
    def get_metadata(self) -> PluginMetadata:
        """Return plugin metadata"""
        if not self._metadata:
            raise NotImplementedError("Plugin metadata not set. Call set_metadata() first.")
        return self._metadata
    
    def get_tools(self) -> List[Type[BaseTool]]:
        """Return list of tool classes"""
        return self._tools
    
    def initialize(self, client: CodestralClient) -> bool:
        """Default initialization - can be overridden"""
        return True
    
    def cleanup(self) -> None:
        """Default cleanup - can be overridden"""
        pass