"""
Tool system for Codestral CLI
"""

from .base import BaseTool, ToolManager
from .code_tools import CodeAnalyzer, CodeReviewer, TestGenerator, DocGenerator
from .git_tools import GitHelper, CommitMessageGenerator
from .shell_tools import CommandExplainer, CommandSuggester
from .debug_tools import ErrorDebugger

__all__ = [
    "BaseTool",
    "ToolManager",
    "CodeAnalyzer",
    "CodeReviewer",
    "TestGenerator",
    "DocGenerator",
    "GitHelper",
    "CommitMessageGenerator",
    "CommandExplainer",
    "CommandSuggester",
    "ErrorDebugger",
]
