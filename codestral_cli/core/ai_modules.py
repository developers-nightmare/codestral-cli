"""
Modular AI System - Reusable AI components that don't break when new features are added
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Callable
from ..core.client import CodestralClient
from ..core.exceptions import ValidationError


class AIModule(ABC):
    """
    Base class for modular AI components
    Each module is self-contained and reusable
    """

    def __init__(self, client: CodestralClient, name: str):
        self.client = client
        self.name = name
        self._system_prompt = self._get_system_prompt()
        
    @abstractmethod
    def _get_system_prompt(self) -> str:
        """Get the system prompt for this AI module"""
        pass
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input and return result"""
        pass
    
    def _safe_ai_call(self, messages: List[Dict[str, str]], max_tokens: int = 500) -> str:
        """Make a safe AI call with error handling"""
        try:
            return self.client.chat_completion(messages, max_tokens=max_tokens)
        except Exception as e:
            return f"AI module '{self.name}' error: {str(e)}"


class CodeAnalysisModule(AIModule):
    """Modular code analysis AI component"""

    def _get_system_prompt(self) -> str:
        return """You are a code analysis expert. Analyze code for:
1. Structure and architecture
2. Code quality and maintainability  
3. Potential bugs and issues
4. Performance considerations
5. Security concerns

Provide concise, actionable feedback in a structured format."""

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        code = input_data.get('code', '')
        language = input_data.get('language', 'unknown')
        focus_areas = input_data.get('focus_areas', ['general'])
        
        if not code:
            return {'error': 'No code provided for analysis'}
            
        prompt = self._build_analysis_prompt(code, language, focus_areas)
        
        messages = [
            {"role": "system", "content": self._system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        result = self._safe_ai_call(messages, max_tokens=1000)
        
        return {
            'analysis': result,
            'language': language,
            'focus_areas': focus_areas,
            'module': self.name
        }
    
    def _build_analysis_prompt(self, code: str, language: str, focus_areas: List[str]) -> str:
        focus_str = ", ".join(focus_areas)
        return f"""Analyze this {language} code focusing on: {focus_str}

```{language}
{code[:2000]}  # Limit for context
```

Provide structured analysis with clear sections and actionable recommendations."""


class CodeReviewModule(AIModule):
    """Modular code review AI component"""

    def _get_system_prompt(self) -> str:
        return """You are a senior code reviewer. Provide thorough, constructive code reviews focusing on:
1. Code correctness and logic
2. Best practices and conventions
3. Readability and maintainability
4. Performance optimizations
5. Security considerations

Be specific and provide examples for improvements."""

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        code = input_data.get('code', '')
        language = input_data.get('language', 'unknown')
        review_type = input_data.get('review_type', 'general')  # general, security, performance
        
        if not code:
            return {'error': 'No code provided for review'}
            
        prompt = self._build_review_prompt(code, language, review_type)
        
        messages = [
            {"role": "system", "content": self._system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        result = self._safe_ai_call(messages, max_tokens=1500)
        
        return {
            'review': result,
            'language': language,
            'review_type': review_type,
            'module': self.name
        }
    
    def _build_review_prompt(self, code: str, language: str, review_type: str) -> str:
        return f"""Perform a {review_type} code review for this {language} code:

```{language}
{code[:2000]}
```

Provide detailed feedback with:
- ✅ What's done well
- ⚠️ Issues to address  
- 💡 Specific improvement suggestions
- 🔧 Code examples where applicable"""


class DocumentationModule(AIModule):
    """Modular documentation generation AI component"""

    def _get_system_prompt(self) -> str:
        return """You are a technical documentation expert. Generate clear, comprehensive documentation that includes:
1. Purpose and functionality overview
2. Parameters and return values
3. Usage examples
4. Edge cases and considerations
5. Proper formatting for the target documentation system"""

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        code = input_data.get('code', '')
        language = input_data.get('language', 'unknown')
        doc_type = input_data.get('doc_type', 'function')  # function, class, module, api
        doc_format = input_data.get('doc_format', 'markdown')  # markdown, rst, docstring
        
        if not code:
            return {'error': 'No code provided for documentation'}
            
        prompt = self._build_doc_prompt(code, language, doc_type, doc_format)
        
        messages = [
            {"role": "system", "content": self._system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        result = self._safe_ai_call(messages, max_tokens=1200)
        
        return {
            'documentation': result,
            'language': language,
            'doc_type': doc_type,
            'doc_format': doc_format,
            'module': self.name
        }
    
    def _build_doc_prompt(self, code: str, language: str, doc_type: str, doc_format: str) -> str:
        return f"""Generate {doc_format} documentation for this {language} {doc_type}:

```{language}
{code[:1500]}
```

Create comprehensive documentation with clear examples and proper formatting."""


class TestGenerationModule(AIModule):
    """Modular test generation AI component"""

    def _get_system_prompt(self) -> str:
        return """You are a test automation expert. Generate comprehensive test suites that include:
1. Unit tests for individual functions/methods
2. Integration tests for component interactions
3. Edge cases and error conditions
4. Proper test structure and organization
5. Mocking and fixtures where appropriate"""

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        code = input_data.get('code', '')
        language = input_data.get('language', 'unknown')
        test_framework = input_data.get('test_framework', 'auto')  # pytest, unittest, jest, etc.
        test_types = input_data.get('test_types', ['unit'])  # unit, integration, e2e
        
        if not code:
            return {'error': 'No code provided for test generation'}
            
        prompt = self._build_test_prompt(code, language, test_framework, test_types)
        
        messages = [
            {"role": "system", "content": self._system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        result = self._safe_ai_call(messages, max_tokens=1500)
        
        return {
            'tests': result,
            'language': language,
            'test_framework': test_framework,
            'test_types': test_types,
            'module': self.name
        }
    
    def _build_test_prompt(self, code: str, language: str, test_framework: str, test_types: List[str]) -> str:
        types_str = ", ".join(test_types)
        framework_str = f"using {test_framework}" if test_framework != 'auto' else ""
        
        return f"""Generate {types_str} tests for this {language} code {framework_str}:

```{language}
{code[:1500]}
```

Create comprehensive tests covering normal cases, edge cases, and error conditions."""


class DebugModule(AIModule):
    """Modular debugging assistance AI component"""

    def _get_system_prompt(self) -> str:
        return """You are a debugging expert. Help identify and fix issues by:
1. Analyzing error messages and stack traces
2. Identifying potential root causes
3. Suggesting specific debugging steps
4. Providing code fixes with explanations
5. Recommending prevention strategies"""

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        error_message = input_data.get('error_message', '')
        code = input_data.get('code', '')
        stack_trace = input_data.get('stack_trace', '')
        language = input_data.get('language', 'unknown')
        context = input_data.get('context', '')
        
        if not error_message and not code:
            return {'error': 'No error message or code provided for debugging'}
            
        prompt = self._build_debug_prompt(error_message, code, stack_trace, language, context)
        
        messages = [
            {"role": "system", "content": self._system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        result = self._safe_ai_call(messages, max_tokens=1200)
        
        return {
            'debug_analysis': result,
            'language': language,
            'module': self.name
        }
    
    def _build_debug_prompt(self, error_message: str, code: str, stack_trace: str, language: str, context: str) -> str:
        parts = []
        
        if error_message:
            parts.append(f"Error message: {error_message}")
        
        if stack_trace:
            parts.append(f"Stack trace:\n{stack_trace}")
            
        if code:
            parts.append(f"Relevant code ({language}):\n```{language}\n{code[:1000]}\n```")
            
        if context:
            parts.append(f"Additional context: {context}")
            
        prompt_content = "\n\n".join(parts)
        
        return f"""{prompt_content}

Please analyze this issue and provide:
1. 🔍 Root cause analysis
2. 🛠️ Specific fix suggestions
3. 🧪 How to test the fix
4. 🛡️ How to prevent similar issues"""


class AIModuleManager:
    """
    Manages AI modules and provides a unified interface
    Modules can be added/removed without affecting existing functionality
    """

    def __init__(self, client: CodestralClient):
        self.client = client
        self.modules: Dict[str, AIModule] = {}
        self._register_default_modules()

    def _register_default_modules(self):
        """Register default AI modules"""
        self.register_module(CodeAnalysisModule(self.client, 'code_analysis'))
        self.register_module(CodeReviewModule(self.client, 'code_review'))
        self.register_module(DocumentationModule(self.client, 'documentation'))
        self.register_module(TestGenerationModule(self.client, 'test_generation'))
        self.register_module(DebugModule(self.client, 'debug'))

    def register_module(self, module: AIModule):
        """Register a new AI module"""
        self.modules[module.name] = module

    def unregister_module(self, name: str):
        """Unregister an AI module"""
        if name in self.modules:
            del self.modules[name]

    def get_module(self, name: str) -> Optional[AIModule]:
        """Get an AI module by name"""
        return self.modules.get(name)

    def list_modules(self) -> List[str]:
        """List all available module names"""
        return list(self.modules.keys())

    def process_with_module(self, module_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input using a specific AI module"""
        module = self.get_module(module_name)
        if not module:
            return {'error': f"Module '{module_name}' not found"}
        
        try:
            return module.process(input_data)
        except Exception as e:
            return {'error': f"Module processing failed: {str(e)}"}

    def auto_select_module(self, task_type: str, input_data: Dict[str, Any]) -> Optional[str]:
        """
        Automatically select appropriate module based on task type
        This enables "code once, use everywhere" functionality
        """
        task_to_module = {
            'analyze': 'code_analysis',
            'review': 'code_review', 
            'document': 'documentation',
            'test': 'test_generation',
            'debug': 'debug'
        }
        
        return task_to_module.get(task_type.lower())

    def process_auto(self, task_type: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Automatically process using the appropriate module
        This is the main "smart" interface
        """
        module_name = self.auto_select_module(task_type, input_data)
        if not module_name:
            return {'error': f"No module available for task type: {task_type}"}
        
        return self.process_with_module(module_name, input_data)


class ModularToolAdapter:
    """
    Adapter to integrate modular AI system with existing tool system
    This ensures backward compatibility while enabling new modular features
    """

    def __init__(self, ai_module_manager: AIModuleManager):
        self.ai_manager = ai_module_manager

    def adapt_tool_request(self, tool_name: str, args: List[str], extra_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Adapt tool request to use modular AI system"""
        
        # Map tool names to AI module tasks
        tool_to_task = {
            'analyze': 'analyze',
            'review': 'review',
            'docs': 'document',
            'test': 'test', 
            'debug': 'debug'
        }
        
        task_type = tool_to_task.get(tool_name)
        if not task_type:
            return {'error': f"Tool '{tool_name}' not supported by modular AI system"}
        
        # Build input data from args and extra_data
        input_data = extra_data or {}
        
        # For file-based tools, try to extract file path from args
        if args and len(args) > 0:
            input_data['file_path'] = args[0]
            
        return self.ai_manager.process_auto(task_type, input_data)

    def enhance_tool_result(self, original_result: str, tool_name: str, context: Dict[str, Any]) -> str:
        """Enhance existing tool results with modular AI insights"""
        try:
            # Add AI-powered enhancements to existing results
            enhancement_prompt = {
                'code': context.get('code', ''),
                'original_result': original_result,
                'task': f"enhance_{tool_name}_result"
            }
            
            # This could use a specialized enhancement module
            # For now, return original result
            return original_result
            
        except Exception:
            return original_result