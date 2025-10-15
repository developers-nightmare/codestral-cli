"""
Dynamic Function Calling System for Codestral CLI
Implements modern AI assistant patterns like GitHub Copilot CLI and Gemini
"""

import os
import json
import subprocess
import requests
from typing import Dict, List, Any, Optional
from .client import CodestralClient
from .config import ConfigManager


class DynamicFunctionCaller:
    """
    Modern AI assistant that creates tools dynamically based on context
    Similar to GitHub Copilot CLI and Gemini's approach
    """
    
    def __init__(self, client: CodestralClient):
        self.client = client
        self.context_cache = {}
        
    def process_request(self, user_input: str) -> str:
        """
        Process user request with dynamic function calling and intelligent analysis
        Creates context-aware tools on the fly and provides intelligent responses
        """
        try:
            # 1. Gather context about current environment
            context = self._gather_context()
            
            # 2. Create dynamic tools based on context and request
            tools = self._create_dynamic_tools(user_input, context)
            
            # 3. Use Codestral with dynamic tools and intelligent analysis prompt
            system_prompt = self._create_context_aware_prompt(context)
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ]
            
            # 4. Make function calling request
            response = self._chat_with_tools(messages, tools)
            
            # 5. Execute any tool calls and get intelligent analysis
            if self._has_tool_calls(response):
                # Execute tools first
                tool_results = self._execute_dynamic_tools(response, context)
                
                # Now get AI analysis of the results
                analysis_prompt = f"""
User asked: "{user_input}"

Tool execution results:
{tool_results}

Provide a concise, intelligent response that directly answers the user's question. 
- For "what's in X" questions: briefly summarize the key purpose/contents
- For "check X" questions: give key observations and insights  
- For "show/list" questions: highlight important items or patterns
- Keep responses conversational and helpful, not overly formal
"""
                
                analysis_response = self._get_intelligent_analysis(analysis_prompt)
                return f"{analysis_response}\n\n---\n\n**Raw Tool Output:**\n{tool_results}"
            else:
                # Return AI response directly
                return self._extract_content(response)
                
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def _get_intelligent_analysis(self, analysis_prompt: str) -> str:
        """Get intelligent analysis from AI based on tool results"""
        try:
            # Create a more focused prompt for concise, intelligent responses
            focused_prompt = f"""
You are an expert developer assistant. Analyze the tool results and provide a concise, intelligent response.

{analysis_prompt}

GUIDELINES:
- Be concise and direct (2-4 sentences max for simple questions)
- Focus on what the user actually asked for
- Don't over-explain basic concepts
- Use a conversational, helpful tone
- Only provide detailed analysis if the user asked for analysis specifically
- For simple "what's in X" questions, give a brief summary of the key contents/purpose
"""
            
            messages = [
                {"role": "system", "content": "You are an expert software developer. Provide concise, intelligent responses. Don't over-explain unless specifically asked for detailed analysis."},
                {"role": "user", "content": focused_prompt}
            ]
            
            headers = {
                "Authorization": f"Bearer {self.client.config.api_key}",
                "Content-Type": "application/json",
            }
            
            data = {
                "model": self.client.config.model,
                "messages": messages,
                "max_tokens": 300,  # Reduced for more concise responses
                "temperature": 0.1  # Very low temperature for focused responses
            }
            
            response = requests.post(
                f"{self.client.config.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=self.client.config.timeout,
            )
            
            if response.status_code == 200:
                result = response.json()
                choices = result.get("choices", [])
                if choices:
                    return choices[0]["message"]["content"]
            
            return "Analysis unavailable"
            
        except Exception as e:
            return f"Analysis failed: {str(e)}"
    
    def _gather_context(self) -> Dict[str, Any]:
        """Gather information about current environment"""
        context = {
            "cwd": os.getcwd(),
            "files": [],
            "python_files": [],
            "directories": [],
            "git_status": None,
            "git_branch": None,
            "package_files": []
        }
        
        try:
            # Get directory contents
            items = os.listdir(".")
            for item in items:
                if item.startswith('.'):
                    continue
                    
                if os.path.isdir(item):
                    context["directories"].append(item)
                elif item.endswith('.py'):
                    context["python_files"].append(item)
                    context["files"].append(item)
                else:
                    context["files"].append(item)
            
            # Check for important files
            for file in ["main.py", "app.py", "__init__.py", "setup.py", "requirements.txt", "README.md"]:
                if os.path.exists(file):
                    context["package_files"].append(file)
            
            # Get git information
            try:
                git_status = subprocess.run(
                    ["git", "status", "--porcelain"], 
                    capture_output=True, text=True, timeout=5
                )
                if git_status.returncode == 0:
                    context["git_status"] = git_status.stdout.strip()
                    
                git_branch = subprocess.run(
                    ["git", "branch", "--show-current"], 
                    capture_output=True, text=True, timeout=5
                )
                if git_branch.returncode == 0:
                    context["git_branch"] = git_branch.stdout.strip()
            except:
                pass
                
        except Exception:
            pass
            
        return context
    
    def _create_dynamic_tools(self, user_input: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create tools dynamically based on user request and context"""
        tools = []
        
        # Always include basic file operations
        tools.extend([
            {
                "type": "function",
                "function": {
                    "name": "read_file",
                    "description": "Read the contents of a file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "Path to the file to read"
                            }
                        },
                        "required": ["file_path"]
                    }
                }
            },
            {
                "type": "function", 
                "function": {
                    "name": "list_directory",
                    "description": "List contents of a directory with file info",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "directory_path": {
                                "type": "string",
                                "description": "Directory to list (default: current directory)"
                            },
                            "show_hidden": {
                                "type": "boolean",
                                "description": "Whether to show hidden files"
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "run_command", 
                    "description": "Execute a shell command safely",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "command": {
                                "type": "string",
                                "description": "Shell command to execute"
                            },
                            "explanation": {
                                "type": "string", 
                                "description": "Brief explanation of what this command does"
                            }
                        },
                        "required": ["command", "explanation"]
                    }
                }
            }
        ])
        
        # Add context-specific tools based on what's available
        if context["python_files"]:
            tools.append({
                "type": "function",
                "function": {
                    "name": "analyze_python_file",
                    "description": "Analyze a Python file for structure, imports, functions, classes",
                    "parameters": {
                        "type": "object", 
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "Python file to analyze"
                            }
                        },
                        "required": ["file_path"]
                    }
                }
            })
            
        if context["git_status"] is not None:
            tools.append({
                "type": "function",
                "function": {
                    "name": "git_operation",
                    "description": "Perform git operations like status, diff, log",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "operation": {
                                "type": "string",
                                "description": "Git operation: status, diff, log, branch"
                            },
                            "args": {
                                "type": "string",
                                "description": "Additional arguments for the git command"
                            }
                        },
                        "required": ["operation"]
                    }
                }
            })
            
        return tools
    
    def _create_context_aware_prompt(self, context: Dict[str, Any]) -> str:
        """Create system prompt with current context"""
        prompt_parts = [
            "You are an intelligent code assistant that uses tools to gather information and then provides expert analysis.",
            "Your job is to use the available tools to answer user questions intelligently, not just dump raw data.",
            "",
            "Available Tools and When to Use Them:",
            "• read_file - When user asks about file contents, code structure, or specific files",
            "• list_directory - When user asks about files in a directory or project structure", 
            "• run_command - When user asks about system info, processes, or needs command execution",
            "• analyze_python_file - When user asks about Python code structure or analysis",
            "• git_operation - When user asks about git status, branches, or version control",
            "",
            "Current Context:",
            f"• Working Directory: {context['cwd']}",
            f"• Python Files: {len(context['python_files'])} files ({', '.join(context['python_files'][:5])}{'...' if len(context['python_files']) > 5 else ''})",
            f"• Directories: {len(context['directories'])} dirs ({', '.join(context['directories'][:3])}{'...' if len(context['directories']) > 3 else ''})",
        ]
        
        if context["git_branch"]:
            prompt_parts.append(f"• Git Branch: {context['git_branch']}")
            
        if context["git_status"]:
            status_lines = context["git_status"].split('\n')[:3]
            prompt_parts.append(f"• Git Status: {len(status_lines)} changes")
            
        if context["package_files"]:
            prompt_parts.append(f"• Key Files: {', '.join(context['package_files'])}")
            
        prompt_parts.extend([
            "",
            "IMPORTANT INSTRUCTIONS:",
            "• Always use appropriate tools to gather information first",
            "• Don't just list raw data - the user will get intelligent analysis after tool execution",
            "• Choose the most relevant tool(s) for each request",
            "• For file questions, use read_file or analyze_python_file",
            "• For directory questions, use list_directory", 
            "• For system questions, use run_command",
            "• For git questions, use git_operation"
        ])
        
        return "\n".join(prompt_parts)
    
    def _chat_with_tools(self, messages: List[Dict], tools: List[Dict]) -> Dict:
        """Make Codestral API call with tools"""
        headers = {
            "Authorization": f"Bearer {self.client.config.api_key}",
            "Content-Type": "application/json",
        }
        
        data = {
            "model": self.client.config.model,
            "messages": messages,
            "tools": tools,
            "tool_choice": "auto",
            "max_tokens": self.client.config.max_tokens,
            "temperature": self.client.config.temperature
        }
        
        response = requests.post(
            f"{self.client.config.base_url}/chat/completions",
            headers=headers,
            json=data,
            timeout=self.client.config.timeout,
        )
        
        if response.status_code != 200:
            raise Exception(f"API request failed: {response.status_code} - {response.text}")
            
        return response.json()
    
    def _has_tool_calls(self, response: Dict) -> bool:
        """Check if response contains tool calls"""
        try:
            choices = response.get("choices", [])
            if choices:
                message = choices[0].get("message", {})
                tool_calls = message.get("tool_calls")
                return tool_calls is not None and len(tool_calls) > 0
        except:
            pass
        return False
    
    def _execute_dynamic_tools(self, response: Dict, context: Dict[str, Any]) -> str:
        """Execute the dynamic tool calls"""
        try:
            choices = response.get("choices", [])
            message = choices[0].get("message", {})
            tool_calls = message.get("tool_calls", [])
            
            results = []
            
            for call in tool_calls:
                function_info = call.get("function", {})
                function_name = function_info.get("name", "")
                
                try:
                    arguments_str = function_info.get("arguments", "{}")
                    arguments = json.loads(arguments_str) if isinstance(arguments_str, str) else arguments_str
                    
                    # Execute the function
                    result = self._execute_function(function_name, arguments, context)
                    results.append(f"🔧 {function_name}: {result}")
                    
                except Exception as e:
                    results.append(f"❌ {function_name}: Error - {str(e)}")
            
            return "\n\n".join(results)
            
        except Exception as e:
            return f"❌ Tool execution error: {str(e)}"
    
    def _execute_function(self, function_name: str, arguments: Dict, context: Dict[str, Any]) -> str:
        """Execute a specific function with given arguments"""
        
        if function_name == "read_file":
            return self._read_file(arguments.get("file_path", ""))
            
        elif function_name == "list_directory":
            return self._list_directory(
                arguments.get("directory_path", "."),
                arguments.get("show_hidden", False)
            )
            
        elif function_name == "run_command":
            return self._run_command(
                arguments.get("command", ""),
                arguments.get("explanation", "")
            )
            
        elif function_name == "analyze_python_file":
            return self._analyze_python_file(arguments.get("file_path", ""))
            
        elif function_name == "git_operation":
            return self._git_operation(
                arguments.get("operation", ""),
                arguments.get("args", "")
            )
            
        else:
            return f"Unknown function: {function_name}"
    
    def _read_file(self, file_path: str) -> str:
        """Read file contents safely"""
        try:
            if not file_path or not os.path.exists(file_path):
                return f"File not found: {file_path}"
            
            if os.path.getsize(file_path) > 100000:  # 100KB limit
                return f"File too large: {file_path} (>100KB)"
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Add line numbers for code files
            if file_path.endswith(('.py', '.js', '.java', '.cpp', '.c', '.h')):
                lines = content.split('\n')
                numbered_lines = [f"{i+1:3d}: {line}" for i, line in enumerate(lines[:100])]
                if len(lines) > 100:
                    numbered_lines.append(f"... ({len(lines) - 100} more lines)")
                content = '\n'.join(numbered_lines)
            
            return f"📄 {file_path}:\n{content}"
            
        except Exception as e:
            return f"Error reading {file_path}: {str(e)}"
    
    def _list_directory(self, directory_path: str, show_hidden: bool = False) -> str:
        """List directory contents with details"""
        try:
            if not os.path.exists(directory_path):
                return f"Directory not found: {directory_path}"
            
            items = []
            for item in sorted(os.listdir(directory_path)):
                if not show_hidden and item.startswith('.'):
                    continue
                
                item_path = os.path.join(directory_path, item)
                if os.path.isdir(item_path):
                    items.append(f"📁 {item}/")
                else:
                    try:
                        size = os.path.getsize(item_path)
                        size_str = self._format_size(size)
                        items.append(f"📄 {item} ({size_str})")
                    except:
                        items.append(f"📄 {item}")
            
            result = f"📁 Directory: {os.path.abspath(directory_path)}\n"
            result += "\n".join(items[:50])  # Limit to 50 items
            if len(items) > 50:
                result += f"\n... and {len(items) - 50} more items"
            
            return result
            
        except Exception as e:
            return f"Error listing directory: {str(e)}"
    
    def _run_command(self, command: str, explanation: str) -> str:
        """Execute shell command safely"""
        try:
            # Safety checks - but allow common safe commands
            dangerous_commands = ['rm -rf', 'del /f', 'format', 'sudo rm', 'chmod 777', 'dd if=']
            if any(dangerous in command.lower() for dangerous in dangerous_commands):
                return f"⚠️ Command blocked for safety: {command}"
            
            # Allow common safe commands
            safe_commands = ['ls', 'ps', 'top', 'df', 'free', 'uptime', 'whoami', 'pwd', 'find', 'grep', 'cat', 'head', 'tail']
            command_parts = command.split()
            if not command_parts:
                return "❌ Empty command"
                
            base_command = command_parts[0]
            
            # Execute command with timeout
            if base_command in safe_commands or base_command.startswith(('git', 'python', 'node', 'npm')):
                result = subprocess.run(
                    command.split(),
                    capture_output=True,
                    text=True,
                    timeout=15,
                    cwd=os.getcwd()
                )
                
                output = []
                output.append(f"💻 Command: {command}")
                if explanation:
                    output.append(f"📝 Purpose: {explanation}")
                
                if result.stdout:
                    # Limit output but show meaningful results
                    stdout_lines = result.stdout.strip().split('\n')
                    if len(stdout_lines) > 50:
                        output.append(f"📤 Output (first 50 lines):\n" + '\n'.join(stdout_lines[:50]))
                        output.append(f"... ({len(stdout_lines) - 50} more lines)")
                    else:
                        output.append(f"📤 Output:\n{result.stdout.strip()}")
                        
                if result.stderr:
                    stderr_lines = result.stderr.strip().split('\n')
                    if len(stderr_lines) > 10:
                        output.append(f"⚠️ Errors (first 10 lines):\n" + '\n'.join(stderr_lines[:10]))
                    else:
                        output.append(f"⚠️ Errors:\n{result.stderr.strip()}")
                
                output.append(f"✅ Exit code: {result.returncode}")
                
                return "\n".join(output)
            else:
                return f"⚠️ Command '{base_command}' not in safe commands list. Safe commands: {', '.join(safe_commands[:10])}..."
            
        except subprocess.TimeoutExpired:
            return f"⏱️ Command timed out: {command}"
        except FileNotFoundError:
            return f"❌ Command not found: {command.split()[0]}"
        except Exception as e:
            return f"❌ Command failed: {str(e)}"
    
    def _analyze_python_file(self, file_path: str) -> str:
        """Analyze Python file structure"""
        try:
            if not file_path.endswith('.py') or not os.path.exists(file_path):
                return f"Invalid Python file: {file_path}"
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            lines = content.split('\n')
            analysis = [f"🐍 Python Analysis: {file_path}"]
            analysis.append(f"📏 Lines: {len(lines)}")
            
            # Find imports
            imports = [line.strip() for line in lines if line.strip().startswith(('import ', 'from '))]
            if imports:
                analysis.append(f"📦 Imports ({len(imports)}):")
                for imp in imports[:10]:
                    analysis.append(f"  {imp}")
                if len(imports) > 10:
                    analysis.append(f"  ... and {len(imports) - 10} more")
            
            # Find functions
            functions = [line.strip() for line in lines if line.strip().startswith('def ')]
            if functions:
                analysis.append(f"🔧 Functions ({len(functions)}):")
                for func in functions[:10]:
                    analysis.append(f"  {func.split('(')[0]}()")
                if len(functions) > 10:
                    analysis.append(f"  ... and {len(functions) - 10} more")
            
            # Find classes
            classes = [line.strip() for line in lines if line.strip().startswith('class ')]
            if classes:
                analysis.append(f"🏗️ Classes ({len(classes)}):")
                for cls in classes:
                    analysis.append(f"  {cls.split('(')[0]}:")
            
            return "\n".join(analysis)
            
        except Exception as e:
            return f"Error analyzing Python file: {str(e)}"
    
    def _git_operation(self, operation: str, args: str = "") -> str:
        """Perform git operations"""
        try:
            cmd_parts = ["git", operation]
            if args:
                cmd_parts.extend(args.split())
            
            result = subprocess.run(
                cmd_parts,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            output = [f"🌿 Git {operation}:"]
            if result.stdout:
                output.append(result.stdout[:1000])
            if result.stderr:
                output.append(f"⚠️ {result.stderr[:500]}")
            
            return "\n".join(output)
            
        except Exception as e:
            return f"Git operation failed: {str(e)}"
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size"""
        if size_bytes < 1024:
            return f"{size_bytes}B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes/1024:.1f}KB"
        else:
            return f"{size_bytes/(1024*1024):.1f}MB"
    
    def _extract_content(self, response: Dict) -> str:
        """Extract text content from response"""
        try:
            choices = response.get("choices", [])
            if choices:
                message = choices[0].get("message", {})
                return message.get("content", "No response content")
        except:
            pass
        return "Error extracting response"