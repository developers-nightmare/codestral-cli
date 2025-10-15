"""
Directory and filesystem tools for navigating and analyzing codebases
"""

import os
import glob
from typing import List, Dict, Any
from .base import BaseTool


class DirectoryAnalyzer(BaseTool):
    """Analyze directory structure and find files"""

    @property
    def name(self) -> str:
        return "list"

    @property
    def description(self) -> str:
        return "List and analyze directory contents, find Python files, and examine codebase structure"

    @property
    def arguments(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "directory_path",
                "type": "string", 
                "description": "Directory path to analyze (default: current directory '.')",
                "required": False
            },
            {
                "name": "file_pattern",
                "type": "string",
                "description": "File pattern to search for (e.g., '*.py', '*.js'). Default: '*.py'",
                "required": False
            }
        ]

    @property
    def aliases(self) -> List[str]:
        return ["ls", "dir", "find"]

    def execute(self, args: List[str]) -> str:
        directory = args[0] if args else "."
        pattern = args[1] if len(args) > 1 else "*.py"
        
        return self._analyze_directory(directory, pattern)

    def _analyze_directory(self, directory: str, pattern: str) -> str:
        """Analyze directory structure and contents"""
        try:
            if not os.path.exists(directory):
                return f"❌ Directory '{directory}' not found"
            
            if not os.path.isdir(directory):
                return f"❌ '{directory}' is not a directory"
            
            # Get directory contents
            all_items = []
            py_files = []
            directories = []
            
            try:
                items = os.listdir(directory)
                for item in sorted(items):
                    item_path = os.path.join(directory, item)
                    if os.path.isdir(item_path):
                        directories.append(item)
                    elif item.endswith('.py'):
                        py_files.append(item)
                        all_items.append(f"📄 {item}")
                    else:
                        all_items.append(f"📄 {item}")
            except PermissionError:
                return f"❌ Permission denied accessing '{directory}'"
            
            # Search for files matching pattern
            pattern_matches = []
            if pattern != "*.py":
                try:
                    pattern_path = os.path.join(directory, pattern)
                    pattern_matches = glob.glob(pattern_path)
                    pattern_matches = [os.path.basename(p) for p in pattern_matches]
                except Exception:
                    pattern_matches = []
            
            # Build result
            result = [f"📁 Directory Analysis: {os.path.abspath(directory)}"]
            result.append("=" * 60)
            
            # Show directories
            if directories:
                result.append(f"\n📂 Subdirectories ({len(directories)}):")
                for d in directories[:10]:  # Limit to first 10
                    result.append(f"   📁 {d}/")
                if len(directories) > 10:
                    result.append(f"   ... and {len(directories) - 10} more directories")
            
            # Show Python files
            if py_files:
                result.append(f"\n🐍 Python Files ({len(py_files)}):")
                for py_file in py_files[:15]:  # Show more Python files
                    file_path = os.path.join(directory, py_file)
                    try:
                        size = os.path.getsize(file_path)
                        size_str = self._format_size(size)
                        result.append(f"   📄 {py_file} ({size_str})")
                    except:
                        result.append(f"   📄 {py_file}")
                        
                if len(py_files) > 15:
                    result.append(f"   ... and {len(py_files) - 15} more Python files")
            
            # Show pattern matches if different from Python files
            if pattern_matches and pattern != "*.py":
                result.append(f"\n🔍 Files matching '{pattern}' ({len(pattern_matches)}):")
                for match in pattern_matches[:10]:
                    result.append(f"   📄 {match}")
                if len(pattern_matches) > 10:
                    result.append(f"   ... and {len(pattern_matches) - 10} more matches")
            
            # Provide suggestions for next steps
            if py_files:
                result.append(f"\n💡 Suggestions:")
                result.append(f"   • Analyze a specific file: 'analyze {py_files[0]}'")
                result.append(f"   • Review code quality: 'review {py_files[0]}'")
                if len(py_files) > 1:
                    result.append(f"   • Check another file: 'analyze {py_files[1]}'")
            
            # Show summary
            total_files = len([item for item in all_items if item.startswith("📄")])
            result.append(f"\n📊 Summary: {len(directories)} directories, {total_files} files, {len(py_files)} Python files")
            
            return "\n".join(result)
            
        except Exception as e:
            return f"❌ Error analyzing directory: {str(e)}"
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        if size_bytes < 1024:
            return f"{size_bytes}B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes/1024:.1f}KB"
        else:
            return f"{size_bytes/(1024*1024):.1f}MB"


class PythonFileFinder(BaseTool):
    """Find and suggest Python files to analyze"""

    @property
    def name(self) -> str:
        return "find-python"

    @property
    def description(self) -> str:
        return "Find Python files in current directory and suggest files to analyze"

    @property
    def arguments(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "directory",
                "type": "string",
                "description": "Directory to search in (default: current directory)",
                "required": False
            }
        ]

    def execute(self, args: List[str]) -> str:
        directory = args[0] if args else "."
        return self._find_python_files(directory)

    def _find_python_files(self, directory: str) -> str:
        """Find Python files and suggest which ones to analyze"""
        try:
            py_files = []
            
            # Look for Python files
            for root, dirs, files in os.walk(directory):
                # Skip hidden directories and common non-source directories
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'node_modules', '.git']]
                
                for file in files:
                    if file.endswith('.py'):
                        rel_path = os.path.relpath(os.path.join(root, file), directory)
                        py_files.append(rel_path)
            
            if not py_files:
                return f"❌ No Python files found in '{directory}'"
            
            # Categorize files by importance
            main_files = [f for f in py_files if os.path.basename(f) in ['main.py', 'app.py', '__main__.py', 'run.py']]
            init_files = [f for f in py_files if os.path.basename(f) == '__init__.py']
            other_files = [f for f in py_files if f not in main_files and f not in init_files]
            
            result = [f"🔍 Python Files Found in {os.path.abspath(directory)}"]
            result.append("=" * 60)
            
            if main_files:
                result.append("\n🚀 Main/Entry Files:")
                for f in main_files:
                    result.append(f"   📄 {f}")
            
            if other_files:
                result.append(f"\n🐍 Python Files ({len(other_files)}):")
                for f in sorted(other_files)[:10]:
                    result.append(f"   📄 {f}")
                if len(other_files) > 10:
                    result.append(f"   ... and {len(other_files) - 10} more files")
            
            if init_files:
                result.append(f"\n📦 Package Files ({len(init_files)}):")
                for f in sorted(init_files)[:5]:
                    result.append(f"   📄 {f}")
                if len(init_files) > 5:
                    result.append(f"   ... and {len(init_files) - 5} more package files")
            
            # Suggest next actions
            result.append("\n💡 Suggested Actions:")
            if main_files:
                result.append(f"   • Analyze entry point: 'analyze {main_files[0]}'")
                result.append(f"   • Review main file: 'review {main_files[0]}'")
            elif other_files:
                result.append(f"   • Analyze code: 'analyze {other_files[0]}'")
                result.append(f"   • Review quality: 'review {other_files[0]}'")
            
            result.append("   • Get directory overview: 'list .'")
            
            return "\n".join(result)
            
        except Exception as e:
            return f"❌ Error finding Python files: {str(e)}"