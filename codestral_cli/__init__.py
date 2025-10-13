"""
Codestral CLI - A modular AI-powered coding assistant
"""

__version__ = "2.1.0"  # Bumped for async support
__author__ = "Codestral CLI Contributors"

from .core.client import CodestralClient
from .core.cli import CodestralCLI
from .tools.base import ToolManager

# Async imports (optional)
try:
    from .core.async_client import AsyncCodestralClient
    from .core.async_cli import AsyncCodestralCLI
    __all__ = ["CodestralClient", "CodestralCLI", "ToolManager", "AsyncCodestralClient", "AsyncCodestralCLI"]
except ImportError:
    __all__ = ["CodestralClient", "CodestralCLI", "ToolManager"]
