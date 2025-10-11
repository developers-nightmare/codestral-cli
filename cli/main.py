#!/usr/bin/env python3
"""
Codestral CLI - A GitHub Copilot-like CLI using Codestral as the AI provider
"""

import argparse
import requests
import json
import sys
import os
from datetime import datetime

class CodestralCLI:
    def __init__(self):
        # Get API key from environment variable or configuration
        self.api_key = os.environ.get('MISTRAL_API_KEY')
        if not self.api_key:
            # Try to load from config file
            config_path = os.path.expanduser('~/.codestral/config.json')
            if os.path.exists(config_path):
                try:
                    with open(config_path, 'r') as f:
                        config = json.load(f)
                        self.api_key = config.get('api_key')
                except (json.JSONDecodeError, IOError):
                    pass
        
        if not self.api_key:
            print("❌ Error: Mistral API key not found!")
            print("Set it using one of these methods:")
            print("1. Environment variable: export MISTRAL_API_KEY='your-key'")
            print("2. Config file: ~/.codestral/config.json")
            print("3. Direct configuration in the code")
            sys.exit(1)
            
        self.base_url = "https://codestral.mistral.ai/v1"
        self.model = "codestral-latest"
        
    def print_banner(self):
        """Print the CLI banner"""
        print("🚀 Codestral CLI")
        print("💡 AI-powered coding assistant using Codestral")
        print("🔗 Model: codestral-latest")
        print("─" * 50)
        
    def chat_completion(self, messages, max_tokens=2000, temperature=0.1):
        """Make a chat completion request to Codestral"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": 0.95
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code != 200:
                raise Exception(f"API Error: {response.text}")
                
            result = response.json()
            return result["choices"][0]["message"]["content"]
            
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def interactive_mode(self):
        """Run in interactive mode"""
        self.print_banner()
        print("💬 Interactive mode - Type your questions or 'exit' to quit")
        print("📝 Examples:")
        print("   • Write a Python function to sort a list")
        print("   • Explain how async/await works in JavaScript")
        print("   • Create a REST API endpoint in Flask")
        print()
        
        conversation = []
        
        while True:
            try:
                user_input = input("👤 You: ").strip()
                
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    print("👋 Goodbye!")
                    break
                    
                if not user_input:
                    continue
                
                # Add user message to conversation
                conversation.append({"role": "user", "content": user_input})
                
                print("🤖 Codestral: ", end="", flush=True)
                
                # Get response from Codestral
                response = self.chat_completion(conversation)
                print(response)
                print()
                
                # Add assistant response to conversation
                conversation.append({"role": "assistant", "content": response})
                
                # Keep conversation history manageable (last 10 messages)
                if len(conversation) > 10:
                    conversation = conversation[-10:]
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def prompt_mode(self, prompt, max_tokens=2000):
        """Handle single prompt mode"""
        self.print_banner()
        
        messages = [{"role": "user", "content": prompt}]
        
        print(f"👤 Prompt: {prompt}")
        print("🤖 Codestral response:")
        print("─" * 50)
        
        response = self.chat_completion(messages, max_tokens)
        print(response)
        print()
        
    def code_mode(self, prompt):
        """Enhanced mode for coding tasks"""
        self.print_banner()
        
        # Enhanced system prompt for coding
        system_prompt = """You are Codestral, an expert coding assistant. You excel at:
        - Writing clean, efficient, and well-documented code
        - Explaining complex programming concepts
        - Debugging and optimizing code
        - Following best practices and coding standards
        - Creating complete, runnable examples
        
        Always provide practical, executable code when possible."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        print(f"👤 Coding request: {prompt}")
        print("🤖 Codestral solution:")
        print("─" * 50)
        
        response = self.chat_completion(messages, max_tokens=2500)
        print(response)
        print()

def main():
    parser = argparse.ArgumentParser(
        description="Codestral CLI - AI-powered coding assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  codestral-cli                                    # Interactive mode
  codestral-cli -p "Write a Python web scraper"   # Single prompt
  codestral-cli -c "Create a REST API in Flask"   # Coding mode
  codestral-cli --code "Debug this JavaScript"    # Coding mode
        """
    )
    
    parser.add_argument(
        "-p", "--prompt", 
        type=str, 
        help="Single prompt to send to Codestral"
    )
    
    parser.add_argument(
        "-c", "--code",
        type=str,
        help="Coding-focused prompt with enhanced system instructions"
    )
    
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=2000,
        help="Maximum tokens in response (default: 2000)"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="Codestral CLI 1.0.0"
    )
    
    args = parser.parse_args()
    
    cli = CodestralCLI()
    
    try:
        if args.code:
            cli.code_mode(args.code)
        elif args.prompt:
            cli.prompt_mode(args.prompt, args.max_tokens)
        else:
            cli.interactive_mode()
            
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()