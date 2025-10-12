"""
Codestral CLI - A modular AI-powered coding assistant
"""

__version__ = "2.0.0"
__author__ = "Codestral CLI Contributors"

from .core.client import CodestralClient
from .core.cli import CodestralCLI
from .tools.base import ToolManager

__all__ = ["CodestralClient", "CodestralCLI", "ToolManager"]
