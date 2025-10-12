#!/usr/bin/env python3
"""
Legacy entry point - redirects to new modular CLI
"""

print("🔄 Redirecting to new modular Codestral CLI...")
print(
    "💡 The CLI has been upgraded! Use 'python3 main.py' or install with 'pip install -e .'"
)

import sys
import os

# Add parent directory to path and import new CLI
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from codestral_cli.core.cli import main

if __name__ == "__main__":
    main()
