#!/usr/bin/env python3
"""
Function Calling Demo - Showcasing Codestral's Native Function Calling Capabilities
Demonstrates how Codestral AI intelligently selects and uses tools based on user requests.
"""

import os
import sys
import json

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from codestral_cli.core.client import CodestralClient
from codestral_cli.tools.base import ToolManager
from codestral_cli.core.codestral_function_calling import CodestralFunctionCaller, EnhancedCodestralAgent


def demo_tool_schema_generation():
    """Demonstrate automatic tool schema generation"""
    print("🛠️  FUNCTION CALLING SCHEMAS")
    print("=" * 60)
    
    client = CodestralClient()
    tool_manager = ToolManager(client)
    function_caller = CodestralFunctionCaller(client, tool_manager)
    
    schemas = function_caller.get_available_tools_schema()
    
    print(f"✅ Generated {len(schemas)} Codestral-compatible tool schemas:")
    print()
    
    for i, schema in enumerate(schemas, 1):
        func = schema["function"]
        params = func["parameters"]["properties"]
        required = func["parameters"].get("required", [])
        
        print(f"{i:2d}. 🔧 {func['name']}")
        print(f"     📝 {func['description']}")
        print(f"     ⚙️  Parameters: {list(params.keys())}")
        if required:
            print(f"     ⭐ Required: {required}")
        print()
    
    return schemas


def demo_intelligent_tool_selection():
    """Demonstrate AI-powered tool selection"""
    print("🤖 INTELLIGENT TOOL SELECTION")
    print("=" * 60)
    
    client = CodestralClient()
    tool_manager = ToolManager(client)
    function_caller = CodestralFunctionCaller(client, tool_manager)
    
    # Test cases showing how Codestral intelligently chooses tools
    test_cases = [
        "Can you review the main.py file?",
        "Explain the command 'docker run -it --rm ubuntu'", 
        "Debug this error: ImportError: No module named 'requests'",
        "Generate tests for utils.py",
        "What's the weather like?",  # Should not trigger tools
        "Help me commit my changes",
        "Analyze the complexity of src/app.py"
    ]
    
    for i, user_input in enumerate(test_cases, 1):
        print(f"{i}. 💬 User: {user_input}")
        
        try:
            result = function_caller.process_user_input_with_function_calling(user_input)
            
            if result['type'] == 'function_calls':
                print(f"   🎯 AI Decision: Use tools")
                for call in result.get('tool_calls', []):
                    args_str = ', '.join(f"{k}='{v}'" for k, v in call['arguments'].items())
                    print(f"   🔧 Tool Call: {call['name']}({args_str})")
                    
            elif result['type'] == 'conversation':
                print(f"   💭 AI Decision: Regular conversation")
                content = result.get('content', '')[:100]
                print(f"   📝 Response: {content}...")
                
            else:
                print(f"   ❌ Error: {result.get('error', 'Unknown')}")
                
        except Exception as e:
            print(f"   ❌ Exception: {str(e)}")
            
        print()


def demo_function_execution():
    """Demonstrate complete function calling workflow"""
    print("⚡ FUNCTION EXECUTION DEMO")
    print("=" * 60)
    
    client = CodestralClient()
    tool_manager = ToolManager(client)
    agent = EnhancedCodestralAgent(client, tool_manager)
    
    # Create a sample file to work with
    sample_file = "/tmp/demo_code.py"
    sample_code = '''def fibonacci(n):
    """Calculate Fibonacci number recursively."""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n-1)

# Test the functions
if __name__ == "__main__":
    print(f"Fibonacci(10): {fibonacci(10)}")
    print(f"Factorial(5): {factorial(5)}")
'''
    
    with open(sample_file, 'w') as f:
        f.write(sample_code)
    
    print(f"📁 Created sample file: {sample_file}")
    print()
    
    # Test complete workflow
    test_requests = [
        f"Please analyze the code in {sample_file}",
        f"Can you review {sample_file} and suggest improvements?",
        "Explain the command 'ls -la'"
    ]
    
    for i, request in enumerate(test_requests, 1):
        print(f"{i}. 🗣️  Request: {request}")
        print("   " + "─" * 50)
        
        try:
            # Process with function calling
            plan = agent.process_user_input(request, use_function_calling=True)
            
            # Execute the plan
            result = agent.execute_plan(plan)
            
            # Show truncated result
            lines = result.split('\n')
            if len(lines) > 10:
                shown_lines = lines[:10]
                shown_lines.append(f"   ... ({len(lines)-10} more lines)")
                result = '\n'.join(shown_lines)
            
            print(f"   📋 Result:\n{result}")
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        print()
    
    # Cleanup
    try:
        os.remove(sample_file)
    except:
        pass


def demo_streaming_function_calling():
    """Demonstrate streaming function calls"""
    print("🌊 STREAMING FUNCTION CALLS")
    print("=" * 60)
    
    client = CodestralClient()
    tool_manager = ToolManager(client)
    from codestral_cli.core.codestral_function_calling import CodestralStreamingFunctionCaller
    streaming_caller = CodestralStreamingFunctionCaller(client, tool_manager)
    
    print("🚧 Streaming function calling is implemented but requires")
    print("   additional server-sent events handling for full demo.")
    print("   See codestral_function_calling.py for implementation details.")
    print()


def demo_custom_tool_integration():
    """Show how to create and integrate custom tools"""
    print("🔧 CUSTOM TOOL INTEGRATION")
    print("=" * 60)
    
    from codestral_cli.tools.base import BaseTool
    
    class WeatherTool(BaseTool):
        """Example custom tool for weather information"""
        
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
                }
            ]
        
        def execute(self, args):
            location = args[0] if args else "Unknown"
            return f"🌤️  Mock weather for {location}: Sunny, 22°C"
    
    # Register custom tool
    client = CodestralClient()
    tool_manager = ToolManager(client)
    weather_tool = WeatherTool(client)
    tool_manager.register_tool(weather_tool)
    
    print("✅ Registered custom weather tool")
    print(f"📋 Schema: {json.dumps(weather_tool.to_codestral_schema(), indent=2)}")
    
    # Test with function calling
    function_caller = CodestralFunctionCaller(client, tool_manager)
    
    print("\n🧪 Testing custom tool integration...")
    result = function_caller.process_user_input_with_function_calling(
        "What's the weather in Paris?"
    )
    
    if result['type'] == 'function_calls':
        print("✅ Custom tool was selected by AI!")
        for call in result['tool_calls']:
            if call['name'] == 'weather':
                print(f"🎯 Weather tool call: {call['arguments']}")
    else:
        print("💭 AI chose conversation mode instead")


def main():
    """Run all function calling demos"""
    
    if not os.environ.get("MISTRAL_API_KEY"):
        print("❌ MISTRAL_API_KEY not set. Please set it first:")
        print("   export MISTRAL_API_KEY='your-key-here'")
        return
    
    print("🚀 CODESTRAL FUNCTION CALLING DEMO")
    print("=" * 60)
    print("Showcasing Mistral AI's native function calling capabilities")
    print("integrated with Codestral CLI's powerful developer tools.")
    print("=" * 60)
    print()
    
    try:
        # Run all demos
        demo_tool_schema_generation()
        print()
        
        demo_intelligent_tool_selection() 
        print()
        
        demo_function_execution()
        print()
        
        demo_streaming_function_calling()
        print()
        
        demo_custom_tool_integration()
        print()
        
        print("🎉 DEMO COMPLETE!")
        print("=" * 60)
        print("Key Features Demonstrated:")
        print("✅ Automatic tool schema generation")
        print("✅ AI-powered intelligent tool selection") 
        print("✅ Complete function calling workflow")
        print("✅ Custom tool integration")
        print("✅ Streaming function calls (implementation ready)")
        print()
        print("💡 Next Steps:")
        print("   • Try interactive mode: python3 main.py")
        print("   • Explore tools: /help in interactive mode")
        print("   • Create custom tools following BaseTool pattern")
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()