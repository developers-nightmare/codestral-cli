"""
Code-related tools for analysis, review, and generation
"""

import os
from pathlib import Path
from typing import List

from .base import BaseTool
from ..utils.file_handler import FileHandler


class CodeAnalyzer(BaseTool):
    """Analyze code files for structure, complexity, and issues"""
    
    @property
    def name(self) -> str:
        return "analyze"
    
    @property
    def description(self) -> str:
        return "Analyze a code file for structure, complexity, and potential issues"
    
    @property
    def aliases(self) -> List[str]:
        return ["analyse"]
    
    def execute(self, args: List[str]) -> str:
        self.validate_args(args, min_args=1)
        
        file_path = args[0]
        if not os.path.exists(file_path):
            return f"❌ File not found: {file_path}"
        
        try:
            content = FileHandler.read_file(file_path)
            language = FileHandler.detect_language(file_path)
            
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
    """Review code and provide detailed feedback"""
    
    @property
    def name(self) -> str:
        return "review"
    
    @property
    def description(self) -> str:
        return "Perform detailed code review with feedback and suggestions"
    
    def execute(self, args: List[str]) -> str:
        if args:
            # Review file
            file_path = args[0]
            if not os.path.exists(file_path):
                return f"❌ File not found: {file_path}"
            
            try:
                content = FileHandler.read_file(file_path)
                language = FileHandler.detect_language(file_path)
                
                return self._review_code(content, language, file_path)
            except Exception as e:
                return f"❌ Error reading file: {str(e)}"
        else:
            return "❌ Please provide a file path to review"
    
    def _review_code(self, code: str, language: str = None, file_path: str = None) -> str:
        """Review provided code"""
        lang_hint = f" ({language})" if language else ""
        file_hint = f" from {file_path}" if file_path else ""
        
        prompt = f"""Please conduct a thorough code review{lang_hint}{file_hint}:

```{language or 'text'}
{code[:3000]}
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
    """Generate unit tests for code"""
    
    @property
    def name(self) -> str:
        return "test"
    
    @property
    def description(self) -> str:
        return "Generate comprehensive unit tests for code"
    
    @property
    def aliases(self) -> List[str]:
        return ["tests", "unittest"]
    
    def execute(self, args: List[str]) -> str:
        self.validate_args(args, min_args=1)
        
        file_path = args[0]
        if not os.path.exists(file_path):
            return f"❌ File not found: {file_path}"
        
        try:
            content = FileHandler.read_file(file_path)
            language = FileHandler.detect_language(file_path)
            
            prompt = f"""Generate comprehensive unit tests for this {language} code:

```{language}
{content[:2500]}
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
    """Generate documentation for code"""
    
    @property
    def name(self) -> str:
        return "docs"
    
    @property
    def description(self) -> str:
        return "Generate documentation for code functions and classes"
    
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
                content = FileHandler.read_file(input_text)
                language = FileHandler.detect_language(input_text)
                return self._generate_docs_for_file(content, language, input_text)
            except Exception as e:
                return f"❌ Error reading file: {str(e)}"
        else:
            # Treat as code snippet
            return self._generate_docs_for_code(input_text)
    
    def _generate_docs_for_file(self, content: str, language: str, file_path: str) -> str:
        """Generate documentation for an entire file"""
        prompt = f"""Generate comprehensive documentation for this {language} file ({file_path}):

```{language}
{content[:3000]}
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