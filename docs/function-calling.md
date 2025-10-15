# 🔧 Function Calling with Codestral CLI

## Overview

Codestral CLI implements **native function calling** using Mistral AI's advanced function calling capabilities. This allows the AI to intelligently select and execute developer tools based on natural language requests, creating a seamless developer experience.

## 🚀 Key Features

- **🤖 AI-Powered Tool Selection**: Codestral automatically chooses the right tools for your requests
- **📋 Automatic Schema Generation**: Tools are automatically converted to Mistral-compatible function schemas  
- **⚡ Real-time Execution**: Function calls are executed immediately with results displayed
- **🔄 Streaming Support**: Real-time streaming function calls during conversations
- **🛠️ Extensible Architecture**: Easy to add custom tools and functions
- **💬 Hybrid Mode**: Seamlessly switches between tool execution and conversation

## 🎯 How It Works

### 1. Schema Generation
```python
# Tools automatically generate Mistral-compatible schemas
{
  "type": "function",
  "function": {
    "name": "review",
    "description": "Perform detailed code review with feedback and suggestions",
    "parameters": {
      "type": "object", 
      "properties": {
        "file_path": {
          "type": "string",
          "description": "Path to the file to review"
        }
      },
      "required": ["file_path"]
    }
  }
}
```

### 2. AI Tool Selection
```python
# User request
"Can you review the main.py file?"

# Codestral AI automatically selects and calls:
review(file_path="main.py")
```

### 3. Execution & Results
```python
# Tool executes and returns formatted results
"✅ review: ## Code Review Results
- Function complexity: Medium
- Potential improvements: Add error handling
- Security issues: None detected"
```

## 🛠️ Available Tools

### Code Tools
- **`analyze`** - Analyze code structure and complexity
- **`review`** - Perform detailed code review  
- **`test`** - Generate comprehensive unit tests
- **`docs`** - Generate documentation for code
- **`search`** - Search code patterns semantically

### Git Tools  
- **`commit`** - Generate conventional commit messages
- **`git`** - Get help with Git workflows

### Shell Tools
- **`explain`** - Explain shell commands in detail
- **`suggest`** - Suggest commands for tasks

### Debug Tools
- **`debug`** - Analyze and debug error messages

## 💻 Usage Examples

### Interactive Mode
```bash
$ codestral-cli

👤 You: Review the src/app.py file for security issues

🤖 Codestral: I'll analyze your file for security concerns...
[Automatically calls review(file_path="src/app.py", focus="security")]

✅ Security Review Complete:
- No SQL injection vulnerabilities found
- Input validation present
- Authentication properly implemented
- Recommendation: Add rate limiting
```

### Direct API Usage
```python
from codestral_cli.core.codestral_function_calling import CodestralFunctionCaller

# Initialize
client = CodestralClient() 
tool_manager = ToolManager(client)
function_caller = CodestralFunctionCaller(client, tool_manager)

# Process user input
result = function_caller.process_user_input_with_function_calling(
    "Generate tests for utils.py"
)

if result['type'] == 'function_calls':
    # Execute the function calls
    results = function_caller.execute_function_calls(result['tool_calls'])
    print(results)
```

## 🔧 Creating Custom Tools

### Step 1: Define Tool Class
```python
from codestral_cli.tools.base import BaseTool

class WeatherTool(BaseTool):
    @property
    def name(self) -> str:
        return "weather"
    
    @property
    def description(self) -> str:
        return "Get weather information for a location"
    
    @property
    def arguments(self):
        return [
            {
                "name": "location",
                "type": "string", 
                "description": "City name or location",
                "required": True
            },
            {
                "name": "units",
                "type": "string",
                "description": "Temperature units (celsius/fahrenheit)",
                "required": False
            }
        ]
    
    def execute(self, args):
        location = args[0] if args else "Unknown"
        units = args[1] if len(args) > 1 else "celsius"
        
        # Your weather API integration here
        return f"🌤️ Weather in {location}: 22°C, Sunny"
```

### Step 2: Register Tool
```python
# Register with tool manager
tool_manager.register_tool(WeatherTool(client))

# Now available for function calling
"What's the weather in Paris?" → weather(location="Paris")
```

## ⚡ Advanced Features

### Streaming Function Calls
```python
from codestral_cli.core.codestral_function_calling import CodestralStreamingFunctionCaller

streaming_caller = CodestralStreamingFunctionCaller(client, tool_manager)

def on_stream_chunk(chunk_type, data):
    if chunk_type == 'tool_calls':
        print(f"🔧 Tool call: {data}")
    elif chunk_type == 'content':
        print(f"💬 Content: {data}")

result = streaming_caller.process_streaming_with_function_calling(
    "Analyze main.py and suggest improvements",
    callback=on_stream_chunk
)
```

### Enhanced Agent with Fallback
```python
from codestral_cli.core.codestral_function_calling import EnhancedCodestralAgent

agent = EnhancedCodestralAgent(client, tool_manager)

# Tries function calling first, falls back to conversation
plan = agent.process_user_input("Help me debug this error", use_function_calling=True)
result = agent.execute_plan(plan)
```

### Custom Schema Generation
```python
class CustomTool(BaseTool):
    def to_codestral_schema(self):
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "custom_param": {
                            "type": "string",
                            "description": "Custom parameter",
                            "enum": ["option1", "option2", "option3"]
                        }
                    },
                    "required": ["custom_param"]
                }
            }
        }
```

## 🔍 Function Calling Best Practices

### Tool Design
- **Clear Names**: Use descriptive, action-oriented names
- **Rich Descriptions**: Provide detailed tool and parameter descriptions
- **Proper Types**: Use correct JSON Schema types (`string`, `number`, `boolean`, `array`, `object`)
- **Required Fields**: Mark essential parameters as required
- **Examples**: Include example values in parameter descriptions

### Schema Quality
```python
# ❌ Poor schema
{
    "name": "tool1",
    "description": "Does stuff",
    "parameters": {
        "properties": {
            "input": {"type": "string"}
        }
    }
}

# ✅ Good schema  
{
    "name": "analyze_code",
    "description": "Analyze code file for complexity, security issues, and performance bottlenecks",
    "parameters": {
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Absolute or relative path to the code file to analyze (supports .py, .js, .java, .cpp files)"
            },
            "focus": {
                "type": "string", 
                "description": "Analysis focus area: 'security', 'performance', 'complexity', or 'all'",
                "enum": ["security", "performance", "complexity", "all"]
            }
        },
        "required": ["file_path"]
    }
}
```

### Error Handling
```python
def execute(self, args):
    try:
        # Validate inputs
        if not args or not args[0]:
            return "❌ Error: File path is required"
        
        file_path = args[0]
        
        if not os.path.exists(file_path):
            return f"❌ Error: File '{file_path}' not found"
            
        # Execute tool logic
        result = self._analyze_file(file_path)
        return f"✅ Analysis complete:\n{result}"
        
    except Exception as e:
        return f"❌ Error during analysis: {str(e)}"
```

## 📊 Performance & Scaling

### Schema Optimization
- **Minimal Schemas**: Only include necessary parameters
- **Efficient Descriptions**: Clear but concise descriptions
- **Type Constraints**: Use enums for limited options
- **Smart Defaults**: Provide sensible default values

### Execution Optimization
```python
# Cache expensive operations
class AnalyzeTool(BaseTool):
    def __init__(self, client):
        super().__init__(client)
        self._cache = {}
    
    def execute(self, args):
        file_path = args[0]
        
        # Check cache first
        if file_path in self._cache:
            return self._cache[file_path]
            
        result = self._analyze_file(file_path)
        self._cache[file_path] = result
        return result
```

### Batch Operations
```python
# Support multiple files
{
    "file_paths": {
        "type": "array",
        "items": {"type": "string"},
        "description": "List of file paths to analyze"
    }
}
```

## 🚀 Integration Examples

### VS Code Extension
```typescript
// VS Code extension using Codestral proxy
const response = await fetch('http://localhost:8080/v1/chat/completions', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        messages: [{role: 'user', content: 'Review current file'}],
        tools: toolSchemas,
        tool_choice: 'auto'
    })
});
```

### CLI Integration
```bash
# Direct function calling
codestral-cli "Analyze main.py for security issues"

# With specific tool
codestral-cli "/review main.py --focus security"
```

### API Integration
```python
import requests

response = requests.post('http://localhost:8080/v1/chat/completions', {
    'json': {
        'messages': [{'role': 'user', 'content': 'Generate tests for utils.py'}],
        'tools': tool_schemas,
        'tool_choice': 'auto'
    }
})
```

## 🛡️ Security Considerations

### Safe Tool Execution
```python
def execute(self, args):
    # Validate file paths
    file_path = os.path.abspath(args[0])
    if not file_path.startswith('/safe/directory/'):
        return "❌ Error: Access denied"
    
    # Sanitize inputs
    safe_args = [self._sanitize_input(arg) for arg in args]
    
    # Execute safely
    return self._safe_execute(safe_args)
```

### Input Validation
```python
def _validate_file_path(self, file_path):
    """Validate file path for security"""
    # Check for path traversal
    if '..' in file_path or file_path.startswith('/'):
        raise ValidationError("Invalid file path")
    
    # Check file extension
    allowed_extensions = ['.py', '.js', '.java', '.cpp', '.h']
    if not any(file_path.endswith(ext) for ext in allowed_extensions):
        raise ValidationError("Unsupported file type")
    
    return os.path.abspath(file_path)
```

## 📚 Resources

- **[Mistral AI Function Calling Docs](https://docs.mistral.ai/capabilities/function_calling/)**
- **[OpenAI Function Calling Standard](https://platform.openai.com/docs/guides/function-calling)**
- **[JSON Schema Reference](https://json-schema.org/)**
- **[Codestral CLI Examples](../examples/)**

## 🧪 Testing Your Functions

Run the comprehensive demo to see function calling in action:

```bash
# Test all function calling features
python3 examples/function_calling_demo.py

# Test specific tools
python3 -c "
from codestral_cli.core.client import CodestralClient
from codestral_cli.tools.base import ToolManager  
from codestral_cli.core.codestral_function_calling import CodestralFunctionCaller

client = CodestralClient()
tool_manager = ToolManager(client)
caller = CodestralFunctionCaller(client, tool_manager)

result = caller.process_user_input_with_function_calling('Analyze main.py')
print(result)
"
```

---

**Built with ❤️ using Mistral AI's powerful function calling capabilities**