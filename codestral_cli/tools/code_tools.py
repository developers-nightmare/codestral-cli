"""
Code-related tools for analysis, review, and generation with advanced file handling
"""

import os
from pathlib import Path
from typing import List, Optional

from .base import BaseTool
from ..utils.file_handler import AdvancedFileHandler


class CodeAnalyzer(BaseTool):
    """Analyze code files for structure, complexity, and issues with advanced memory mapping"""

    def __init__(self, client):
        super().__init__(client)
        self.file_handler = AdvancedFileHandler()

    @property
    def name(self) -> str:
        return "analyze"

    @property
    def description(self) -> str:
        return "Analyze a code file for structure, complexity, and potential issues (supports large files)"

    @property
    def arguments(self) -> List[dict]:
        return [
            {
                "name": "file_path",
                "type": "string",
                "description": "The path to the code file to analyze.",
                "required": True,
            }
        ]

    @property
    def aliases(self) -> List[str]:
        return ["analyse"]

    def execute(self, args: List[str]) -> str:
        self.validate_args(args, min_args=1)

        file_path = args[0]
        if not os.path.exists(file_path):
            return f"❌ File not found: {file_path}"

        try:
            # Use smart file reading with memory mapping
            content = self.file_handler.read_file_smart(file_path)
            language = AdvancedFileHandler.detect_language(file_path)

            prompt = f"""Analyze this {language} file ({file_path}):

```{language}
{content[:3000]}  # Limiting content for API
```

Provide a comprehensive analysis including:
1. **Overview**: What this file does and its main purpose
2. **Structure**: Key functions, classes, and their relationships
3. **Code Quality**: Readability, maintainability, and best practices
4. **Complexity**: Identify complex areas that might need refactoring
5. **Dependencies**: External libraries and internal imports
6. **Potential Issues**: Bugs, security concerns, or performance problems
7. **Suggestions**: Specific improvements and optimizations

Format the response with clear sections and actionable recommendations."""

            return self.client.chat_completion([{"role": "user", "content": prompt}])

        except Exception as e:
            return f"❌ Error analyzing file: {str(e)}"


class CodeReviewer(BaseTool):
    """Review code and provide detailed feedback with advanced file handling"""
    
    def __init__(self, client):
        super().__init__(client)
        self.file_handler = AdvancedFileHandler()

    @property
    def name(self) -> str:
        return "review"

    @property
    def description(self) -> str:
        return "Perform detailed code review with feedback and suggestions (supports large files)"

    @property
    def arguments(self) -> List[dict]:
        return [
            {
                "name": "file_path",
                "type": "string",
                "description": "The path to the code file to review.",
                "required": True,
            },
            {
                "name": "focus",
                "type": "string", 
                "description": "Optional focus area (security, performance, readability, etc.)",
                "required": False,
            }
        ]

    def execute(self, args: List[str]) -> str:
        if args:
            # Review file
            file_path = args[0]
            focus_area = args[1] if len(args) > 1 else None
            
            if not os.path.exists(file_path):
                return f"❌ File not found: {file_path}"

            try:
                # Use contextual reading with focus area as query
                content = self.file_handler.get_contextual_file_content(
                    file_path, 
                    query=focus_area
                )
                language = AdvancedFileHandler.detect_language(file_path)

                return self._review_code(content, language, file_path, focus_area)
            except Exception as e:
                return f"❌ Error reading file: {str(e)}"
        else:
            return "❌ Please provide a file path to review"

    def _review_code(
        self, code: str, language: Optional[str] = None, file_path: Optional[str] = None, focus: Optional[str] = None
    ) -> str:
        """Review provided code with optional focus area"""
        lang_hint = f" ({language})" if language else ""
        file_hint = f" from {file_path}" if file_path else ""

        focus_hint = f" with special attention to {focus}" if focus else ""
        prompt = f"""Please conduct a thorough code review{lang_hint}{file_hint}{focus_hint}:

```{language or 'text'}
{code[:5000]}  # Increased limit for better context
```

Focus on these aspects:

🔍 **Code Quality**:
   - Readability and clarity
   - Naming conventions
   - Code organization
   
🛡️ **Best Practices**:
   - Language-specific conventions  
   - Design patterns usage
   - Error handling
   
🚀 **Performance**:
   - Efficiency concerns
   - Memory usage
   - Optimization opportunities
   
🔐 **Security**:
   - Potential vulnerabilities
   - Input validation
   - Data handling
   
🧪 **Maintainability**:
   - Code complexity
   - Documentation needs
   - Testing considerations
   
📝 **Specific Suggestions**:
   - Line-by-line improvements
   - Refactoring recommendations
   - Alternative approaches

Provide actionable feedback with examples where helpful."""

        return self.client.chat_completion([{"role": "user", "content": prompt}])


class TestGenerator(BaseTool):
    """Generate unit tests for code with advanced file handling"""
    
    def __init__(self, client):
        super().__init__(client)
        self.file_handler = AdvancedFileHandler()

    @property
    def name(self) -> str:
        return "test"

    @property
    def description(self) -> str:
        return "Generate comprehensive unit tests for code (supports large files)"

    @property
    def arguments(self) -> List[dict]:
        return [
            {
                "name": "file_path",
                "type": "string",
                "description": "The path to the code file to generate tests for.",
                "required": True,
            }
        ]

    @property
    def aliases(self) -> List[str]:
        return ["tests", "unittest"]

    def execute(self, args: List[str]) -> str:
        self.validate_args(args, min_args=1)

        file_path = args[0]
        if not os.path.exists(file_path):
            return f"❌ File not found: {file_path}"

        try:
            # Use smart file reading for better handling of large files
            content = self.file_handler.read_file_smart(file_path)
            language = AdvancedFileHandler.detect_language(file_path)

            prompt = f"""Generate comprehensive unit tests for this {language} code:

```{language}
{content[:5000]}  # Increased for better context
```

Requirements:
1. **Framework**: Use appropriate testing framework for {language}
2. **Coverage**: Test all public functions/methods
3. **Edge Cases**: Include boundary conditions and error cases
4. **Test Structure**: Organize tests logically with clear names
5. **Assertions**: Use appropriate assertion methods
6. **Setup/Teardown**: Include necessary setup and cleanup code
7. **Mocking**: Mock external dependencies where appropriate

Provide:
- Complete, runnable test code
- Clear test method names that describe what's being tested  
- Comments explaining complex test scenarios
- Instructions for running the tests

Format as proper test file that can be saved and executed."""

            return self.client.chat_completion([{"role": "user", "content": prompt}])

        except Exception as e:
            return f"❌ Error generating tests: {str(e)}"


class DocGenerator(BaseTool):
    """Generate documentation for code with advanced file handling"""
    
    def __init__(self, client):
        super().__init__(client)
        self.file_handler = AdvancedFileHandler()

    @property
    def name(self) -> str:
        return "docs"

    @property
    def description(self) -> str:
        return "Generate documentation for code functions and classes (supports large files)"

    @property
    def arguments(self) -> List[dict]:
        return [
            {
                "name": "input_text",
                "type": "string",
                "description": "The file path or code snippet to generate documentation for.",
                "required": True,
            }
        ]

    @property
    def aliases(self) -> List[str]:
        return ["doc", "documentation"]

    def execute(self, args: List[str]) -> str:
        if not args:
            return "❌ Please provide either a file path or code snippet"

        input_text = " ".join(args)

        # Check if it's a file path
        if os.path.exists(input_text):
            try:
                # Use smart file reading
                content = self.file_handler.read_file_smart(input_text)
                language = AdvancedFileHandler.detect_language(input_text)
                return self._generate_docs_for_file(content, language, input_text)
            except Exception as e:
                return f"❌ Error reading file: {str(e)}"
        else:
            # Treat as code snippet
            return self._generate_docs_for_code(input_text)

    def _generate_docs_for_file(
        self, content: str, language: str, file_path: str
    ) -> str:
        """Generate documentation for an entire file"""
        prompt = f"""Generate comprehensive documentation for this {language} file ({file_path}):

```{language}
{content[:5000]}  # Increased limit for better documentation context
```

Create documentation that includes:

📋 **Module/File Overview**:
   - Purpose and main functionality
   - Key components and their relationships
   - Usage examples

🔧 **API Documentation**:
   - Function/method signatures with parameters
   - Return values and types
   - Exception handling
   - Usage examples for each function

📝 **Code Comments**:
   - Inline comments for complex logic
   - Docstrings in appropriate format for {language}
   - Type hints where applicable

🎯 **Usage Guide**:
   - How to import and use
   - Common use cases
   - Best practices

Format according to {language} documentation standards (JSDoc, pydoc, etc.)."""

        return self.client.chat_completion([{"role": "user", "content": prompt}])

    def _generate_docs_for_code(self, code: str) -> str:
        """Generate documentation for a code snippet"""
        prompt = f"""Generate documentation for this code snippet:

```
{code}
```

Provide:
1. **Function/Class Description**: What it does and why
2. **Parameters**: Detailed description of inputs
3. **Returns**: What the function returns
4. **Examples**: Usage examples with expected output
5. **Notes**: Important behavior, side effects, or considerations
6. **Properly Formatted Docstring**: Ready to paste into code

Make the documentation clear, comprehensive, and follow standard conventions."""

        return self.client.chat_completion([{"role": "user", "content": prompt}])


class SmartFileSearch(BaseTool):
    """Search for code patterns using vector-based semantic search"""
    
    def __init__(self, client):
        super().__init__(client)
        self.file_handler = AdvancedFileHandler(enable_vector_memory=True)

    @property
    def name(self) -> str:
        return "search"

    @property
    def description(self) -> str:
        return "Search for code patterns or content using semantic similarity"

    @property
    def arguments(self) -> List[dict]:
        return [
            {
                "name": "query",
                "type": "string",
                "description": "Search query (e.g., 'error handling', 'database connection', 'async function')",
                "required": True,
            },
            {
                "name": "file_path",
                "type": "string",
                "description": "Optional file path to search within (if not provided, searches all indexed files)",
                "required": False,
            }
        ]

    @property
    def aliases(self) -> List[str]:
        return ["find", "grep"]

    def execute(self, args: List[str]) -> str:
        if not args:
            return "❌ Please provide a search query"

        query = args[0]
        file_path = args[1] if len(args) > 1 else None

        try:
            # If file_path is provided, index it first
            if file_path:
                if not os.path.exists(file_path):
                    return f"❌ File not found: {file_path}"
                
                # Index the file for searching
                content = self.file_handler.read_file_smart(file_path)
                if not content.strip():
                    return f"❌ File appears to be empty: {file_path}"
            
            # Search for similar content
            results = self.file_handler.search_similar_content(
                query, 
                file_path=file_path,
                top_k=10
            )
            
            if not results:
                if self.file_handler.enable_vector_memory:
                    return f"🔍 No similar content found for: '{query}'\n" \
                           f"💡 Tip: Try different keywords or index more files first using /analyze or /review"
                else:
                    return f"❌ Vector search is not available. Install required dependencies:\n" \
                           f"pip install sentence-transformers chromadb numpy"
            
            # Format results
            response = f"🔍 **Search Results for: '{query}'**\n\n"
            
            for i, result in enumerate(results[:5], 1):  # Show top 5 results
                relevance = 1 - result['distance']
                metadata = result['metadata']
                
                response += f"**{i}. Relevance: {relevance:.2f}**\n"
                if 'file_path' in metadata:
                    response += f"📁 File: {metadata['file_path']}\n"
                if 'chunk_id' in metadata:
                    response += f"📍 Chunk: {metadata['chunk_id']}\n"
                
                # Show snippet
                content = result['text']
                if len(content) > 300:
                    content = content[:300] + "..."
                
                response += f"```\n{content}\n```\n\n"
            
            if len(results) > 5:
                response += f"... and {len(results) - 5} more results\n"
            
            return response
            
        except Exception as e:
            return f"❌ Search failed: {str(e)}"


class LargeFileAnalyzer(BaseTool):
    """Analyze very large files using sliding window and memory mapping"""
    
    def __init__(self, client):
        super().__init__(client)
        self.file_handler = AdvancedFileHandler()

    @property
    def name(self) -> str:
        return "analyze-large"

    @property
    def description(self) -> str:
        return "Analyze very large files (>10MB) using memory mapping and sliding window"

    @property
    def arguments(self) -> List[dict]:
        return [
            {
                "name": "file_path",
                "type": "string",
                "description": "Path to the large file to analyze",
                "required": True,
            },
            {
                "name": "focus",
                "type": "string",
                "description": "Focus area (e.g., 'functions', 'classes', 'imports', 'errors')",
                "required": False,
            }
        ]

    @property
    def aliases(self) -> List[str]:
        return ["big-file", "large"]

    def execute(self, args: List[str]) -> str:
        if not args:
            return "❌ Please provide a file path"

        file_path = args[0]
        focus = args[1] if len(args) > 1 else None

        if not os.path.exists(file_path):
            return f"❌ File not found: {file_path}"

        try:
            file_size = Path(file_path).stat().st_size
            
            if file_size < 1_000_000:  # Less than 1MB
                return f"💡 File is small ({file_size:,} bytes). Use '/analyze' instead for better performance."
            
            # Get file info
            file_info = AdvancedFileHandler.get_file_info(file_path)
            language = file_info['language']
            
            # Use contextual reading with focus
            content = self.file_handler.get_contextual_file_content(file_path, focus)
            
            prompt = f"""Analyze this large {language} file ({file_info['size_human']}, {file_info.get('lines', 'unknown')} lines):

File: {file_path}
Focus: {focus or 'general analysis'}

{content}

Provide analysis focusing on:
1. **Structure Overview**: High-level organization and architecture
2. **Key Components**: Main functions, classes, and modules
3. **Performance Considerations**: Potential bottlenecks for large files
4. **Memory Usage**: How the code handles memory and resources
5. **Scalability**: Areas that might cause issues with growth
6. **Refactoring Opportunities**: Ways to improve large file maintainability

Given this is a large file, focus on architectural and high-level concerns rather than line-by-line details."""

            return self.client.chat_completion([{"role": "user", "content": prompt}])
            
        except Exception as e:
            return f"❌ Error analyzing large file: {str(e)}"
