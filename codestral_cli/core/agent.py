"""
Intelligent Agent System for Automatic Tool Selection and Execution
"""

import re
import json
from typing import List, Dict, Any, Optional, Tuple
from ..core.client import CodestralClient
from ..tools.base import ToolManager
from ..core.exceptions import ValidationError


class IntentClassifier:
    """Classifies user intent to determine appropriate tool selection"""

    def __init__(self, client: CodestralClient):
        self.client = client
        
        # Intent patterns for quick matching
        self.intent_patterns = {
            'code_review': [
                r'\breview\b.*\bcode\b',
                r'\bcheck\b.*\bfile\b',
                r'\blook\s+at\b.*\.(py|js|java|cpp|c|go|rs)',
                r'\bfeedback\b.*\bcode\b',
                r'\bcode\s+quality\b',
                r'\breview\b.*\.(py|js|java|cpp|c|go|rs|php|rb|swift|kt)'
            ],
            'code_analysis': [
                r'\banalyze\b.*\bcode\b',
                r'\bexamine\b.*\bfile\b',
                r'\bunderstand\b.*\bcode\b',
                r'\bexplain\b.*\.(py|js|java|cpp|c|go|rs)',
                r'\bwhat\s+does\b.*\bfile\b',
                r'\banalyze\b.*\.(py|js|java|cpp|c|go|rs|php|rb|swift|kt)',
                r'\banalysis\b.*\bcode\b'
            ],
            'debug': [
                r'\berror\b.*\bhelp\b',
                r'\bdebug\b',
                r'\bfix\b.*\bbug\b',
                r'\bexception\b',
                r'\btraceback\b',
                r'\bcrash\b',
                r'\bdebug\b.*\berror\b'
            ],
            'git_operation': [
                r'\bcommit\b.*\bmessage\b',
                r'\bgit\b',
                r'\bpush\b',
                r'\bpull\b',
                r'\bbranch\b',
                r'\bmerge\b',
                r'\bcommit\b.*\bchanges\b'
            ],
            'shell_command': [
                r'\bcommand\b.*\bexplain\b',
                r'\bhow\s+to\b.*\brun\b',
                r'\bshell\b',
                r'\bbash\b',
                r'\bterminal\b',
                r'\bexplain\b.*\bcommand\b'
            ],
            'test_generation': [
                r'\btest\b.*\bgenerate\b',
                r'\bunit\s+test\b',
                r'\bwrite\s+test\b',
                r'\btest\s+case\b',
                r'\bgenerate\s+tests\b',
                r'\btests\b.*\.(py|js|java|cpp|c|go|rs)'
            ],
            'documentation': [
                r'\bdocument\b',
                r'\bdocs\b',
                r'\bcomment\b.*\bcode\b',
                r'\bwrite\s+docs\b',
                r'\bapi\s+docs\b',
                r'\bdocumentation\b.*\bgenerate\b'
            ]
        }

    def classify_intent(self, user_input: str) -> Tuple[str, float]:
        """
        Classify user intent based on input text
        Returns: (intent_type, confidence_score)
        """
        user_input_lower = user_input.lower()
        
        # Quick pattern matching first
        best_intent = 'general'
        best_score = 0.0
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, user_input_lower):
                    score = self._calculate_pattern_score(pattern, user_input_lower)
                    if score > best_score:
                        best_score = score
                        best_intent = intent
        
        # If high confidence from patterns, return immediately
        if best_score > 0.8:
            return best_intent, best_score
            
        # Use AI for complex intent classification if needed
        if best_score < 0.5:
            ai_intent, ai_score = self._ai_classify_intent(user_input)
            if ai_score > best_score:
                return ai_intent, ai_score
                
        return best_intent, best_score

    def _calculate_pattern_score(self, pattern: str, text: str) -> float:
        """Calculate confidence score for pattern match"""
        matches = len(re.findall(pattern, text))
        # Basic scoring - can be enhanced with TF-IDF or other methods
        return min(matches * 0.3 + 0.5, 1.0)

    def _ai_classify_intent(self, user_input: str) -> Tuple[str, float]:
        """Use AI to classify complex intents"""
        try:
            prompt = f"""Classify the user's intent from this input: "{user_input}"

Available intents:
- code_review: User wants code reviewed or checked
- code_analysis: User wants to understand or analyze code
- debug: User needs help with errors or debugging
- git_operation: User wants Git-related operations
- shell_command: User wants command line help
- test_generation: User wants to generate tests
- documentation: User wants to generate documentation
- general: General conversation/coding help

Respond with JSON: {{"intent": "intent_name", "confidence": 0.95}}"""

            response = self.client.chat_completion([
                {"role": "user", "content": prompt}
            ], max_tokens=100)
            
            # Try to parse JSON response
            try:
                result = json.loads(response.strip())
                return result.get('intent', 'general'), result.get('confidence', 0.5)
            except json.JSONDecodeError:
                # Fallback parsing
                if 'code_review' in response.lower():
                    return 'code_review', 0.7
                elif 'debug' in response.lower():
                    return 'debug', 0.7
                elif 'git' in response.lower():
                    return 'git_operation', 0.7
                    
        except Exception:
            pass
            
        return 'general', 0.3


class ToolSelector:
    """Selects appropriate tools based on user intent and context"""

    def __init__(self, tool_manager: ToolManager):
        self.tool_manager = tool_manager
        
        # Mapping from intents to tools
        self.intent_to_tools = {
            'code_review': ['review', 'analyze'],
            'code_analysis': ['analyze', 'search'],
            'debug': ['debug'],
            'git_operation': ['git', 'commit'],
            'shell_command': ['explain', 'suggest'],
            'test_generation': ['test'],
            'documentation': ['docs'],
            'general': []  # No specific tool, use conversation mode
        }

    def select_tools(self, intent: str, user_input: str) -> List[str]:
        """Select appropriate tools for the given intent"""
        candidate_tools = self.intent_to_tools.get(intent, [])
        
        # Filter tools based on availability and context
        available_tools = []
        for tool_name in candidate_tools:
            tool = self.tool_manager.get_tool(tool_name)
            if tool and self._is_tool_applicable(tool_name, user_input):
                available_tools.append(tool_name)
                
        return available_tools

    def _is_tool_applicable(self, tool_name: str, user_input: str) -> bool:
        """Check if tool is applicable to the user input"""
        # Basic checks - can be enhanced
        if tool_name in ['review', 'analyze'] and not self._mentions_file(user_input):
            return False
            
        return True

    def _mentions_file(self, text: str) -> bool:
        """Check if text mentions a file"""
        file_patterns = [
            r'\b\w+\.(py|js|java|cpp|c|go|rs|php|rb|swift|kt)\b',
            r'\bfile\b',
            r'\bscript\b'
        ]
        
        for pattern in file_patterns:
            if re.search(pattern, text.lower()):
                return True
        return False


class ArgumentExtractor:
    """Extracts arguments for tool execution from user input"""

    def __init__(self, client: CodestralClient):
        self.client = client

    def extract_arguments(self, tool_name: str, user_input: str, tool_schema: Dict) -> List[str]:
        """Extract arguments for tool execution"""
        # First try pattern-based extraction
        args = self._pattern_extract_args(tool_name, user_input)
        
        # If no args found and tool requires them, use AI extraction
        if not args and self._tool_requires_args(tool_schema):
            args = self._ai_extract_args(tool_name, user_input, tool_schema)
            
        return args

    def _pattern_extract_args(self, tool_name: str, user_input: str) -> List[str]:
        """Extract arguments using patterns"""
        args = []
        
        # File path extraction - handle both with and without extension
        file_matches = re.findall(r'\b(\w+\.(py|js|java|cpp|c|go|rs|php|rb|swift|kt|ts|jsx|tsx))\b', user_input)
        if file_matches:
            args.extend([match[0] for match in file_matches])
            
        # Also look for files without extension but with explicit file indicators
        path_matches = re.findall(r'\b([\w/.-]+\.\w+)\b', user_input)
        for match in path_matches:
            if match not in args and any(ext in match for ext in ['.py', '.js', '.java', '.cpp', '.c', '.go', '.rs']):
                args.append(match)
        
        # Extract quoted arguments
        quoted_matches = re.findall(r'"([^"]*)"', user_input)
        args.extend(quoted_matches)
        
        # Extract single quoted arguments
        single_quoted_matches = re.findall(r"'([^']*)'", user_input)
        args.extend(single_quoted_matches)
        
        return args

    def _ai_extract_args(self, tool_name: str, user_input: str, tool_schema: Dict) -> List[str]:
        """Use AI to extract arguments"""
        try:
            prompt = f"""Extract arguments for the '{tool_name}' tool from this user input: "{user_input}"

Tool schema: {json.dumps(tool_schema, indent=2)}

Extract the required arguments and return as a JSON array.
Example: ["file.py", "optional_arg"]

If no clear arguments can be extracted, return an empty array: []"""

            response = self.client.chat_completion([
                {"role": "user", "content": prompt}
            ], max_tokens=100)
            
            try:
                return json.loads(response.strip())
            except json.JSONDecodeError:
                return []
                
        except Exception:
            return []

    def _tool_requires_args(self, tool_schema: Dict) -> bool:
        """Check if tool requires arguments"""
        params = tool_schema.get('function', {}).get('parameters', {})
        required = params.get('required', [])
        return len(required) > 0


class SmartAgent:
    """
    Intelligent agent that automatically selects and executes appropriate tools
    """

    def __init__(self, client: CodestralClient, tool_manager: ToolManager):
        self.client = client
        self.tool_manager = tool_manager
        self.intent_classifier = IntentClassifier(client)
        self.tool_selector = ToolSelector(tool_manager)
        self.arg_extractor = ArgumentExtractor(client)

    def process_user_input(self, user_input: str) -> Dict[str, Any]:
        """
        Process user input and return execution plan or direct response
        
        Returns:
            {
                'type': 'tool_execution' | 'conversation',
                'tool': str (if tool_execution),
                'args': List[str] (if tool_execution),
                'confidence': float,
                'intent': str,
                'explanation': str
            }
        """
        # Classify intent
        intent, confidence = self.intent_classifier.classify_intent(user_input)
        
        # Select appropriate tools
        candidate_tools = self.tool_selector.select_tools(intent, user_input)
        
        # If no specific tools or low confidence, use conversation mode
        if not candidate_tools or confidence < 0.6:
            return {
                'type': 'conversation',
                'confidence': confidence,
                'intent': intent,
                'explanation': f"Detected intent: {intent} (confidence: {confidence:.2f}) - Using conversation mode"
            }
        
        # Select best tool (for now, take first candidate)
        selected_tool = candidate_tools[0]
        tool = self.tool_manager.get_tool(selected_tool)
        
        if not tool:
            return {
                'type': 'conversation',
                'confidence': 0.0,
                'intent': intent,
                'explanation': f"Tool '{selected_tool}' not available"
            }
        
        # Extract arguments
        tool_schema = tool.to_json_schema()
        args = self.arg_extractor.extract_arguments(selected_tool, user_input, tool_schema)
        
        return {
            'type': 'tool_execution',
            'tool': selected_tool,
            'args': args,
            'confidence': confidence,
            'intent': intent,
            'explanation': f"Auto-selected tool '{selected_tool}' for intent '{intent}' (confidence: {confidence:.2f})"
        }

    def execute_plan(self, plan: Dict[str, Any]) -> str:
        """Execute the generated plan"""
        if plan['type'] == 'tool_execution':
            try:
                result = self.tool_manager.execute_tool(plan['tool'], plan['args'])
                return f"🤖 {plan['explanation']}\n\n{result}"
            except Exception as e:
                return f"❌ Auto-execution failed: {str(e)}\n💡 {plan['explanation']}"
        
        return plan['explanation']