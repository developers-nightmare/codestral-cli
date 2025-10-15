"""
Codestral Native Function Calling Integration
Enhanced AI tool selection using Codestral's built-in function calling capabilities
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple
from ..core.client import CodestralClient
from ..tools.base import ToolManager, BaseTool
from ..core.exceptions import ValidationError


class CodestralFunctionCaller:
    """
    Enhanced function calling using Codestral's native capabilities
    Replaces custom intent classification with AI-powered tool selection
    """

    def __init__(self, client: CodestralClient, tool_manager: ToolManager):
        self.client = client
        self.tool_manager = tool_manager

    def get_available_tools_schema(self) -> List[Dict[str, Any]]:
        """Get all tools in Codestral-compatible function schema format"""
        tools_schema = []
        
        # Get unique tools (avoid duplicates from aliases)
        seen_tools = set()
        for tool in self.tool_manager.tools.values():
            if tool.name not in seen_tools:
                schema = self._convert_tool_to_codestral_schema(tool)
                if schema:
                    tools_schema.append(schema)
                    seen_tools.add(tool.name)
        
        return tools_schema

    def _convert_tool_to_codestral_schema(self, tool: BaseTool) -> Dict[str, Any]:
        """Convert a tool to Codestral function calling schema"""
        try:
            # Get tool arguments with proper types
            properties = {}
            required = []
            
            for arg in tool.arguments:
                arg_name = arg.get("name", "")
                if not arg_name:
                    continue
                    
                properties[arg_name] = {
                    "type": self._map_type_to_json_schema(arg.get("type", "string")),
                    "description": arg.get("description", f"Parameter {arg_name}")
                }
                
                if arg.get("required", False):
                    required.append(arg_name)
            
            # If tool has no explicit arguments, add common ones based on tool type
            if not properties:
                properties = self._get_default_properties_for_tool(tool)
                
            return {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": {
                        "type": "object",
                        "properties": properties,
                        "required": required
                    }
                }
            }
        except Exception as e:
            print(f"Warning: Could not convert tool {tool.name} to schema: {e}")
            return None

    def _map_type_to_json_schema(self, type_str: str) -> str:
        """Map Python types to JSON Schema types"""
        type_mapping = {
            "str": "string",
            "string": "string",
            "int": "number",
            "integer": "number", 
            "float": "number",
            "bool": "boolean",
            "boolean": "boolean",
            "list": "array",
            "dict": "object"
        }
        return type_mapping.get(type_str.lower(), "string")

    def _get_default_properties_for_tool(self, tool: BaseTool) -> Dict[str, Any]:
        """Get default properties for tools that don't define arguments"""
        tool_name = tool.name.lower()
        
        # File-based tools
        if tool_name in ['analyze', 'review', 'test', 'docs']:
            return {
                "file_path": {
                    "type": "string",
                    "description": f"Path to the file to {tool_name}"
                }
            }
        
        # Debug tools  
        elif tool_name == 'debug':
            return {
                "error_message": {
                    "type": "string", 
                    "description": "Error message or exception to debug"
                },
                "context": {
                    "type": "string",
                    "description": "Additional context about the error (optional)"
                }
            }
        
        # Command tools
        elif tool_name in ['explain', 'suggest']:
            return {
                "command": {
                    "type": "string",
                    "description": "Command or task to explain/suggest"
                }
            }
        
        # Default for other tools
        else:
            return {
                "input": {
                    "type": "string",
                    "description": f"Input for the {tool_name} tool"
                }
            }

    def process_user_input_with_function_calling(self, user_input: str) -> Dict[str, Any]:
        """
        Process user input using Codestral's native function calling
        Returns execution plan or conversation response
        """
        try:
            # Get available tools
            tools_schema = self.get_available_tools_schema()
            
            if not tools_schema:
                return {
                    'type': 'conversation',
                    'explanation': 'No tools available, using conversation mode'
                }

            # Prepare messages for Codestral with enhanced system prompt
            messages = [
                {
                    "role": "system", 
                    "content": """You are an AI assistant with access to powerful development tools. You should be proactive about using tools when users request any kind of code analysis, file examination, or development assistance.

ALWAYS use tools for these types of requests:
- "check [file/directory/codebase]" → use analyze or search tools
- "review [file]" → use review tool  
- "analyze [file/code/directory]" → use analyze tool
- "debug [error]" → use debug tool
- "explain [command]" → use explain tool
- "suggest [task]" → use suggest tool
- "generate tests" → use test tool
- "create documentation" → use docs tool
- "help with git" → use git or commit tools

For vague requests like "check py file" or "analyze current folder", make reasonable assumptions:
- Look for common files like main.py, app.py, __init__.py
- Use search tool to find Python files if no specific file mentioned
- Use analyze tool for code examination requests

Only use conversation mode for truly general questions unrelated to development tasks."""
                },
                {
                    "role": "user", 
                    "content": user_input
                }
            ]

            # Make request with function calling
            response = self._chat_completion_with_tools(messages, tools_schema)
            
            # Check if Codestral decided to call functions
            if self._has_tool_calls(response):
                tool_calls = self._extract_tool_calls(response)
                return {
                    'type': 'function_calls',
                    'tool_calls': tool_calls,
                    'confidence': 0.95,
                    'explanation': 'Codestral AI selected appropriate tools',
                    'response': response
                }
            else:
                # Normal conversation response
                content = self._extract_content(response)
                return {
                    'type': 'conversation', 
                    'content': content,
                    'confidence': 0.9,
                    'explanation': 'No tools needed for this request'
                }
                
        except Exception as e:
            return {
                'type': 'error',
                'error': str(e),
                'explanation': f'Function calling failed: {str(e)}'
            }

    def _chat_completion_with_tools(self, messages: List[Dict], tools: List[Dict]) -> Dict:
        """Make chat completion request with tools"""
        # Prepare request data
        data = {
            "model": self.client.config.model,
            "messages": messages,
            "max_tokens": self.client.config.max_tokens,
            "temperature": self.client.config.temperature,
            "tools": tools,
            "tool_choice": "auto"  # Let Codestral decide when to use tools
        }

        # Make API request
        import requests
        headers = {
            "Authorization": f"Bearer {self.client.config.api_key}",
            "Content-Type": "application/json",
        }

        try:
            response = requests.post(
                f"{self.client.config.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=self.client.config.timeout,
            )

            if response.status_code != 200:
                raise Exception(f"API request failed with status {response.status_code}: {response.text}")

            return response.json()
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error during function calling: {str(e)}")

    def _has_tool_calls(self, response: Dict) -> bool:
        """Check if response contains tool calls"""
        try:
            choices = response.get("choices", [])
            if not choices:
                return False
                
            message = choices[0].get("message", {})
            tool_calls = message.get("tool_calls")
            
            return tool_calls is not None and len(tool_calls) > 0
        except:
            return False

    def _extract_tool_calls(self, response: Dict) -> List[Dict]:
        """Extract tool calls from response"""
        try:
            choices = response.get("choices", [])
            if not choices:
                return []
                
            message = choices[0].get("message", {})
            tool_calls = message.get("tool_calls", [])
            
            formatted_calls = []
            for call in tool_calls:
                function_info = call.get("function", {})
                formatted_calls.append({
                    "id": call.get("id", ""),
                    "name": function_info.get("name", ""),
                    "arguments": self._parse_function_arguments(function_info.get("arguments", "{}")),
                    "raw": call
                })
            
            return formatted_calls
            
        except Exception as e:
            print(f"Warning: Could not extract tool calls: {e}")
            return []

    def _parse_function_arguments(self, arguments_str: str) -> Dict:
        """Parse function arguments from JSON string"""
        try:
            if isinstance(arguments_str, str):
                return json.loads(arguments_str)
            elif isinstance(arguments_str, dict):
                return arguments_str
            else:
                return {}
        except json.JSONDecodeError:
            print(f"Warning: Could not parse function arguments: {arguments_str}")
            return {}

    def _extract_content(self, response: Dict) -> str:
        """Extract text content from response"""
        try:
            choices = response.get("choices", [])
            if not choices:
                return "No response received"
                
            message = choices[0].get("message", {})
            return message.get("content", "No content in response")
            
        except Exception as e:
            return f"Error extracting content: {str(e)}"

    def execute_function_calls(self, tool_calls: List[Dict]) -> List[Dict]:
        """Execute the function calls and return results"""
        results = []
        
        for call in tool_calls:
            try:
                tool_name = call.get("name", "")
                arguments = call.get("arguments", {})
                
                # Get the tool
                tool = self.tool_manager.get_tool(tool_name)
                if not tool:
                    results.append({
                        "call_id": call.get("id", ""),
                        "status": "error",
                        "result": f"Tool '{tool_name}' not found"
                    })
                    continue
                
                # Convert arguments dict to args list
                args = self._convert_arguments_to_args_list(arguments, tool)
                
                # Execute the tool
                result = tool.execute(args)
                
                results.append({
                    "call_id": call.get("id", ""),
                    "status": "success", 
                    "result": result,
                    "tool": tool_name,
                    "arguments": arguments
                })
                
            except Exception as e:
                results.append({
                    "call_id": call.get("id", ""),
                    "status": "error",
                    "result": f"Execution failed: {str(e)}",
                    "tool": call.get("name", "unknown")
                })
        
        return results

    def _convert_arguments_to_args_list(self, arguments: Dict, tool: BaseTool) -> List[str]:
        """Convert function arguments dict to tool args list"""
        args = []
        
        # Handle common argument patterns
        if "file_path" in arguments:
            args.append(arguments["file_path"])
        elif "command" in arguments:
            args.append(arguments["command"])
        elif "error_message" in arguments:
            args.append(arguments["error_message"])
            if "context" in arguments:
                args.append(arguments["context"])
        elif "input" in arguments:
            args.append(arguments["input"])
        else:
            # Fallback: add all argument values in order
            for key in sorted(arguments.keys()):
                if arguments[key]:  # Only add non-empty values
                    args.append(str(arguments[key]))
        
        return args


class CodestralStreamingFunctionCaller(CodestralFunctionCaller):
    """
    Streaming version of Codestral function calling
    Handles real-time tool calls during streaming responses
    """

    def process_streaming_with_function_calling(
        self, 
        user_input: str, 
        callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Process user input with streaming function calls
        """
        try:
            tools_schema = self.get_available_tools_schema()
            
            messages = [
                {
                    "role": "system",
                    "content": """You are an AI assistant with access to development tools. 
Use appropriate tools when users request specific actions like code review, file analysis, or debugging."""
                },
                {
                    "role": "user",
                    "content": user_input
                }
            ]

            # Stream the response
            return self._stream_with_tools(messages, tools_schema, callback)
            
        except Exception as e:
            return {
                'type': 'error',
                'error': str(e)
            }

    def _stream_with_tools(
        self, 
        messages: List[Dict], 
        tools: List[Dict], 
        callback: Optional[callable]
    ) -> Dict[str, Any]:
        """Stream response with tool calling support"""
        
        data = {
            "model": self.client.config.model,
            "messages": messages,
            "max_tokens": self.client.config.max_tokens,
            "temperature": self.client.config.temperature,
            "tools": tools,
            "tool_choice": "auto",
            "stream": True
        }

        headers = {
            "Authorization": f"Bearer {self.client.config.api_key}",
            "Content-Type": "application/json",
        }

        import requests
        
        try:
            response = requests.post(
                f"{self.client.config.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=self.client.config.timeout,
                stream=True
            )

            if response.status_code != 200:
                raise Exception(f"Streaming request failed: {response.status_code}")

            # Process streaming response
            collected_content = ""
            tool_calls_buffer = []
            
            for line in response.iter_lines():
                if line:
                    line_text = line.decode('utf-8').strip()
                    
                    if line_text.startswith('data: '):
                        data_text = line_text[6:]
                        
                        if data_text == '[DONE]':
                            break
                            
                        try:
                            chunk = json.loads(data_text)
                            delta = chunk.get('choices', [{}])[0].get('delta', {})
                            
                            # Handle content streaming
                            if 'content' in delta and delta['content']:
                                collected_content += delta['content']
                                if callback:
                                    callback('content', delta['content'])
                            
                            # Handle tool calls
                            if 'tool_calls' in delta:
                                tool_calls_buffer.extend(delta['tool_calls'])
                                if callback:
                                    callback('tool_calls', delta['tool_calls'])
                                    
                        except json.JSONDecodeError:
                            continue

            # Return final result
            if tool_calls_buffer:
                return {
                    'type': 'function_calls',
                    'tool_calls': tool_calls_buffer,
                    'content': collected_content
                }
            else:
                return {
                    'type': 'conversation',
                    'content': collected_content
                }
                
        except Exception as e:
            raise Exception(f"Streaming error: {str(e)}")


class EnhancedCodestralAgent:
    """
    Enhanced smart agent that combines custom logic with Codestral function calling
    Provides fallback and hybrid approaches
    """

    def __init__(self, client: CodestralClient, tool_manager: ToolManager):
        self.client = client
        self.tool_manager = tool_manager
        self.function_caller = CodestralFunctionCaller(client, tool_manager)
        self.streaming_caller = CodestralStreamingFunctionCaller(client, tool_manager)
        
        # Keep the original smart agent as fallback
        from .agent import SmartAgent
        self.fallback_agent = SmartAgent(client, tool_manager)

    def process_user_input(self, user_input: str, use_function_calling: bool = True) -> Dict[str, Any]:
        """
        Enhanced processing with multiple strategies
        """
        if use_function_calling:
            try:
                # Try Codestral function calling first
                result = self.function_caller.process_user_input_with_function_calling(user_input)
                
                # If function calling worked, return it
                if result['type'] != 'error':
                    return result
                    
            except Exception as e:
                print(f"Function calling failed, using fallback: {e}")
        
        # Fallback to original smart agent
        return self.fallback_agent.process_user_input(user_input)

    def execute_plan(self, plan: Dict[str, Any]) -> str:
        """Enhanced plan execution supporting function calls"""
        
        if plan['type'] == 'function_calls':
            # Execute Codestral function calls
            tool_calls = plan.get('tool_calls', [])
            results = self.function_caller.execute_function_calls(tool_calls)
            
            # Format results
            formatted_results = []
            for result in results:
                if result['status'] == 'success':
                    formatted_results.append(f"✅ {result['tool']}: {result['result']}")
                else:
                    formatted_results.append(f"❌ {result['tool']}: {result['result']}")
            
            explanation = plan.get('explanation', 'Executed function calls')
            return f"🤖 {explanation}\n\n" + "\n\n".join(formatted_results)
        
        elif plan['type'] == 'conversation':
            # Return conversation content
            content = plan.get('content', plan.get('explanation', 'No response'))
            return f"💬 {content}"
        
        elif plan['type'] == 'tool_execution':
            # Fallback to original execution
            return self.fallback_agent.execute_plan(plan)
        
        else:
            return f"❌ {plan.get('explanation', 'Unknown plan type')}"