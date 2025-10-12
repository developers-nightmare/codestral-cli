"""
File handling utilities
"""

import os
from pathlib import Path
from typing import Optional


class FileHandler:
    """Handles file operations and language detection"""

    LANGUAGE_MAP = {
        ".py": "Python",
        ".js": "JavaScript",
        ".mjs": "JavaScript",
        ".jsx": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".java": "Java",
        ".cpp": "C++",
        ".cxx": "C++",
        ".cc": "C++",
        ".c": "C",
        ".h": "C",
        ".cs": "C#",
        ".go": "Go",
        ".rs": "Rust",
        ".php": "PHP",
        ".rb": "Ruby",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".kts": "Kotlin",
        ".scala": "Scala",
        ".html": "HTML",
        ".htm": "HTML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".sass": "Sass",
        ".sql": "SQL",
        ".sh": "Shell",
        ".bash": "Bash",
        ".zsh": "Zsh",
        ".yml": "YAML",
        ".yaml": "YAML",
        ".json": "JSON",
        ".xml": "XML",
        ".md": "Markdown",
        ".markdown": "Markdown",
        ".dockerfile": "Dockerfile",
        ".r": "R",
        ".m": "MATLAB",
        ".pl": "Perl",
        ".lua": "Lua",
        ".dart": "Dart",
        ".elm": "Elm",
        ".ex": "Elixir",
        ".exs": "Elixir",
        ".clj": "Clojure",
        ".cljs": "ClojureScript",
        ".hs": "Haskell",
        ".vim": "Vimscript",
    }

    @staticmethod
    def read_file(file_path: str, max_size: int = 100000) -> str:
        """
        Read file content with size limit

        Args:
            file_path: Path to the file
            max_size: Maximum file size to read in bytes

        Returns:
            File content as string

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file is too large
            UnicodeDecodeError: If file can't be decoded as text
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        if path.stat().st_size > max_size:
            raise ValueError(f"File too large (>{max_size} bytes). Use a smaller file.")

        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with different encodings
            for encoding in ["latin-1", "cp1252", "iso-8859-1"]:
                try:
                    with open(path, "r", encoding=encoding) as f:
                        return f.read()
                except UnicodeDecodeError:
                    continue

            raise UnicodeDecodeError(
                "utf-8", b"", 0, 1, "Could not decode file with any common encoding"
            )

    @staticmethod
    def detect_language(file_path: str) -> str:
        """
        Detect programming language from file extension

        Args:
            file_path: Path to the file

        Returns:
            Language name or 'Text' if unknown
        """
        path = Path(file_path)
        ext = path.suffix.lower()

        # Special handling for files without extensions
        if not ext:
            name = path.name.lower()
            if name in ["dockerfile", "makefile", "rakefile"]:
                return name.capitalize()
            elif name.startswith("."):
                # Hidden config files
                return "Config"

        return FileHandler.LANGUAGE_MAP.get(ext, "Text")

    @staticmethod
    def is_text_file(file_path: str) -> bool:
        """
        Check if file appears to be a text file

        Args:
            file_path: Path to the file

        Returns:
            True if file appears to be text
        """
        try:
            with open(file_path, "rb") as f:
                chunk = f.read(1024)

                # Check for null bytes (binary indicator)
                if b"\0" in chunk:
                    return False

                # Try to decode as UTF-8
                try:
                    chunk.decode("utf-8")
                    return True
                except UnicodeDecodeError:
                    pass

                # Check for common text file patterns
                text_chars = sum(1 for b in chunk if 32 <= b <= 126 or b in [9, 10, 13])
                return (text_chars / len(chunk)) > 0.7 if chunk else True

        except Exception:
            return False

    @staticmethod
    def get_file_info(file_path: str) -> dict:
        """
        Get comprehensive file information

        Args:
            file_path: Path to the file

        Returns:
            Dictionary with file information
        """
        path = Path(file_path)

        if not path.exists():
            return {"error": "File not found"}

        stat = path.stat()

        return {
            "name": path.name,
            "extension": path.suffix,
            "language": FileHandler.detect_language(file_path),
            "size": stat.st_size,
            "size_human": FileHandler._format_size(stat.st_size),
            "is_text": FileHandler.is_text_file(file_path),
            "lines": (
                FileHandler._count_lines(file_path)
                if FileHandler.is_text_file(file_path)
                else None
            ),
            "modified": stat.st_mtime,
        }

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """Format file size in human readable format"""
        size_float = float(size_bytes)
        for unit in ["B", "KB", "MB", "GB"]:
            if size_float < 1024:
                return f"{size_float:.1f} {unit}"
            size_float /= 1024
        return f"{size_float:.1f} TB"

    @staticmethod
    def _count_lines(file_path: str) -> Optional[int]:
        """Count lines in a text file"""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return sum(1 for _ in f)
        except Exception:
            return None
