#!/usr/bin/env python3
"""
Basic usage examples for Codestral CLI
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def example_direct_client():
    """Example of using the Codestral client directly"""
    
    if not os.environ.get("MISTRAL_API_KEY"):
        print("❌ MISTRAL_API_KEY not set. Please configure your API key first.")
        print("   export MISTRAL_API_KEY='your-key-here'")
        return False

    try:
        from codestral_cli.core.client import CodestralClient
        from codestral_cli.core.config import ConfigManager
        
        print("=== Direct Client Usage ===")
        
        # Initialize client
        config = ConfigManager()
        client = CodestralClient(config=config)
        
        # Example 1: Simple chat completion
        messages = [
            {"role": "user", "content": "Write a Python function to calculate factorial"}
        ]
        
        response = client.chat_completion(messages, max_tokens=200)
        print(f"Response:\n{response}\n")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def example_proxy_usage():
    """Example of using the proxy server"""
    import requests
    import json
    
    print("=== Proxy Server Usage ===")
    
    # Test if proxy is running
    try:
        response = requests.get("http://localhost:8080/v1/models", timeout=2)
        if response.status_code == 200:
            print("✅ Proxy server is running")
        else:
            print("❌ Proxy server responded with error")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Proxy server not running. Start it with:")
        print("   python3 proxy/server.py")
        return False
    
    # Make a request through the proxy
    data = {
        "messages": [
            {"role": "user", "content": "Write a simple Python hello world"}
        ],
        "max_tokens": 50
    }
    
    try:
        response = requests.post(
            "http://localhost:8080/v1/chat/completions",
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            print(f"Proxy Response:\n{content}\n")
            return True
        else:
            print(f"❌ Proxy error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Proxy request failed: {e}")
        return False


def main():
    """Run all examples"""
    print("🚀 Codestral CLI - Usage Examples")
    print("=" * 50)
    
    # Test direct client
    client_success = example_direct_client()
    
    # Test proxy (optional)
    proxy_success = example_proxy_usage()
    
    print("📊 Results:")
    print(f"   Direct Client: {'✅' if client_success else '❌'}")
    print(f"   Proxy Server: {'✅' if proxy_success else '❌'}")
    
    if client_success:
        print("\n🎉 Codestral CLI is working correctly!")
        print("\n💡 Next steps:")
        print("   python3 main.py                    # Interactive mode")
        print("   python3 main.py -p 'your prompt'  # Single prompt")
        print("   python3 proxy/server.py           # Start proxy server")
    else:
        print("\n❌ Setup incomplete. Please check:")
        print("   1. MISTRAL_API_KEY is set correctly")
        print("   2. Internet connection is working")
        print("   3. Codestral API access is enabled")


if __name__ == "__main__":
    main()
