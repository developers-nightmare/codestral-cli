"""
Response formatting utilities
"""

import re
from typing import List, Tuple


class ResponseFormatter:
    """Formats AI responses for better readability"""
    
    @staticmethod
    def format_code_blocks(text: str) -> str:
        """Format code blocks with proper highlighting indicators"""
        # Add visual separators for code blocks
        text = re.sub(r'```(\w+)?\n', r'┌── Code \1 ──\n```\1\n', text)
        text = re.sub(r'\n```\n', r'\n```\n└────────────\n', text)
        return text
    
    @staticmethod
    def format_response(response: str, prefix: str = "🤖") -> str:
        """Format AI response with prefix and proper spacing"""
        formatted = ResponseFormatter.format_code_blocks(response)
        lines = formatted.split('\n')
        
        # Add prefix to first line
        if lines:
            lines[0] = f"{prefix} {lines[0]}"
        
        return '\n'.join(lines)
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 1000, ellipsis: str = "...") -> str:
        """Truncate text if it's too long"""
        if len(text) <= max_length:
            return text
        
        return text[:max_length - len(ellipsis)] + ellipsis
    
    @staticmethod
    def highlight_keywords(text: str, keywords: List[str]) -> str:
        """Add simple highlighting for keywords (terminal compatible)"""
        for keyword in keywords:
            # Simple highlighting with brackets
            text = re.sub(
                rf'\b{re.escape(keyword)}\b',
                f'[{keyword}]',
                text,
                flags=re.IGNORECASE
            )
        return text
    
    @staticmethod
    def format_file_path(path: str) -> str:
        """Format file paths for display"""
        return f"📄 {path}"
    
    @staticmethod
    def format_command(command: str) -> str:
        """Format shell commands for display"""
        return f"$ {command}"
    
    @staticmethod
    def create_section(title: str, content: str, width: int = 60) -> str:
        """Create a formatted section with title"""
        separator = "─" * width
        return f"\n{title}\n{separator}\n{content}\n"
    
    @staticmethod
    def format_list_items(items: List[str], bullet: str = "•") -> str:
        """Format a list of items"""
        return '\n'.join(f"{bullet} {item}" for item in items)
    
    @staticmethod
    def extract_code_blocks(text: str) -> List[Tuple[str, str]]:
        """Extract code blocks from text"""
        pattern = r'```(\w+)?\n(.*?)\n```'
        matches = re.findall(pattern, text, re.DOTALL)
        return [(lang or 'text', code.strip()) for lang, code in matches]