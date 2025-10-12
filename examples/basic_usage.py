#!/usr/bin/env python3
"""
Basic usage examples for Codestral AI Integration
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def example_cli_usage():
    """Examples of using the CLI programmatically"""
    from cli.main import CodestralCLI

    # Check if API key is available before trying to initialize
    import os

    if not os.environ.get("MISTRAL_API_KEY"):
        print("❌ MISTRAL_API_KEY not set. Please configure your API key first.")
        print("   export MISTRAL_API_KEY='your-key-here'")
        return

    # Initialize the CLI
    cli = CodestralCLI()

    # Example 1: Single prompt
    print("=== Example 1: Code Generation ===")
    messages = [
        {"role": "user", "content": "Write a Python function to calculate factorial"}
    ]
    response = cli.chat_completion(messages)
    print(response)
    print()

    # Example 2: Code explanation
    print("=== Example 2: Code Explanation ===")
    code_to_explain = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
    """

    messages = [{"role": "user", "content": f"Explain this code:\n{code_to_explain}"}]
    response = cli.chat_completion(messages)
    print(response)
    print()


def example_proxy_client():
    """Example of using the proxy server as a client"""
    import requests

    # Check if proxy is running
    try:
        response = requests.get("http://localhost:8080/v1/models", timeout=5)
        if response.status_code != 200:
            print("❌ Proxy server not running. Start it with: python3 proxy/server.py")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Proxy server not running. Start it with: python3 proxy/server.py")
        return

    print("=== Example 3: Using Proxy Server ===")

    # Make a chat completion request
    data = {
        "model": "codestral-latest",
        "messages": [
            {"role": "user", "content": "Write a simple Python web server using Flask"}
        ],
        "max_tokens": 500,
    }

    response = requests.post(
        "http://localhost:8080/v1/chat/completions", json=data, timeout=30
    )

    if response.status_code == 200:
        result = response.json()
        print(result["choices"][0]["message"]["content"])
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")


if __name__ == "__main__":
    print("🚀 Codestral AI Integration - Usage Examples")
    print("=" * 50)

    try:
        example_cli_usage()
        example_proxy_client()

        print("\n✅ Examples completed successfully!")
        print("\n💡 Try these commands:")
        print("   codestral-cli -p 'Your question here'")
        print("   python3 proxy/server.py  # Start proxy server")

    except Exception as e:
        print(f"❌ Error running examples: {e}")
        print("\n🔧 Make sure you have:")
        print("   1. Installed requirements: pip install -r requirements.txt")
        print("   2. Set API key in the configuration files")
        print("   3. Internet connection for Codestral API")
