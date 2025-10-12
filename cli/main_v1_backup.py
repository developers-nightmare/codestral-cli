#!/usr/bin/env python3
"""
Codestral CLI - A GitHub Copilot-like CLI using Codestral as the AI provider
"""

import argparse
import requests
import json
import sys
import os
import time
import threading
import subprocess
import glob
from datetime import datetime
from pathlib import Path


class LoadingIndicator:
    """Animated loading indicator for API calls"""

    def __init__(self, message="🤖 Thinking"):
        self.message = message
        self.is_running = False
        self.thread = None
        self.spinners = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        self.counter = 0

    def _animate(self):
        """Animation loop for the loading indicator"""
        while self.is_running:
            spinner = self.spinners[self.counter % len(self.spinners)]
            print(f"\r{spinner} {self.message}...", end="", flush=True)
            self.counter += 1
            time.sleep(0.1)

    def start(self):
        """Start the loading animation"""
        self.is_running = True
        self.thread = threading.Thread(target=self._animate)
        self.thread.daemon = True
        self.thread.start()

    def stop(self):
        """Stop the loading animation"""
        self.is_running = False
        if self.thread:
            self.thread.join()
        print("\r" + " " * 50 + "\r", end="", flush=True)  # Clear the line


class CodestralTools:
    """Basic tools inspired by GitHub Copilot CLI and Gemini"""

    def __init__(self, cli_instance):
        self.cli = cli_instance

    def explain_command(self, command):
        """Explain a shell command"""
        prompt = f"""Explain this shell command in detail:
        
Command: {command}

Please provide:
1. What the command does
2. Breakdown of each part/flag
3. Example output (if applicable)
4. Any potential risks or considerations
5. Alternative commands or variations"""

        return self.cli.chat_completion([{"role": "user", "content": prompt}])

    def suggest_command(self, task_description):
        """Suggest shell commands for a task"""
        prompt = f"""Suggest shell commands to accomplish this task:

Task: {task_description}

Please provide:
1. The recommended command(s)
2. Brief explanation of what each does
3. Any prerequisites or setup needed
4. Alternative approaches if applicable

Format as practical, copy-pasteable commands with explanations."""

        return self.cli.chat_completion([{"role": "user", "content": prompt}])

    def review_code(self, code, language=None):
        """Review code and provide feedback"""
        lang_hint = f" (Language: {language})" if language else ""
        prompt = f"""Please review this code{lang_hint} and provide constructive feedback:

```
{code}
```

Focus on:
1. Code quality and best practices
2. Potential bugs or issues
3. Performance considerations
4. Security implications
5. Suggestions for improvement
6. Readability and maintainability"""

        return self.cli.chat_completion([{"role": "user", "content": prompt}])

    def debug_error(self, error_message, code_context=None):
        """Help debug an error"""
        context_part = (
            f"\n\nCode context:\n```\n{code_context}\n```" if code_context else ""
        )
        prompt = f"""Help debug this error:

Error message: {error_message}{context_part}

Please provide:
1. Explanation of what the error means
2. Most likely causes
3. Step-by-step debugging approach
4. Potential solutions
5. How to prevent similar errors"""

        return self.cli.chat_completion([{"role": "user", "content": prompt}])

    def generate_commit_message(self, diff_text=None):
        """Generate a commit message based on git diff"""
        if not diff_text:
            try:
                # Try to get git diff
                result = subprocess.run(
                    ["git", "diff", "--cached"],
                    capture_output=True,
                    text=True,
                    cwd=os.getcwd(),
                )
                if result.returncode == 0 and result.stdout.strip():
                    diff_text = result.stdout
                else:
                    # Fallback to unstaged changes
                    result = subprocess.run(
                        ["git", "diff"], capture_output=True, text=True, cwd=os.getcwd()
                    )
                    if result.returncode == 0:
                        diff_text = result.stdout
            except FileNotFoundError:
                return "❌ Git not found. Please install git or provide diff manually."

        if not diff_text or not diff_text.strip():
            return "❌ No changes found. Stage your changes with 'git add' or provide diff manually."

        prompt = f"""Based on this git diff, generate a concise and descriptive commit message:

{diff_text[:2000]}  # Limiting diff size

Follow conventional commit format:
- Use present tense ("add" not "added")
- Start with type: feat, fix, docs, style, refactor, test, chore
- Keep first line under 50 characters
- Add body if needed for complex changes

Examples:
- feat: add user authentication system  
- fix: resolve memory leak in data processor
- docs: update API documentation"""

        return self.cli.chat_completion([{"role": "user", "content": prompt}])

    def analyze_file(self, file_path):
        """Analyze a code file"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            return f"❌ Error reading file: {e}"

        file_ext = Path(file_path).suffix.lower()
        language = self._detect_language(file_ext)

        prompt = f"""Analyze this {language} file ({file_path}):

```
{content[:3000]}  # Limiting content size
```

Provide:
1. Overview of what the file does
2. Main functions/classes and their purpose
3. Code quality assessment
4. Potential improvements
5. Dependencies or imports analysis
6. Any issues or concerns"""

        return self.cli.chat_completion([{"role": "user", "content": prompt}])

    def _detect_language(self, file_ext):
        """Detect programming language from file extension"""
        ext_map = {
            ".py": "Python",
            ".js": "JavaScript",
            ".ts": "TypeScript",
            ".java": "Java",
            ".cpp": "C++",
            ".c": "C",
            ".cs": "C#",
            ".go": "Go",
            ".rs": "Rust",
            ".php": "PHP",
            ".rb": "Ruby",
            ".swift": "Swift",
            ".kt": "Kotlin",
            ".scala": "Scala",
            ".html": "HTML",
            ".css": "CSS",
            ".scss": "SCSS",
            ".sql": "SQL",
            ".sh": "Shell",
            ".yml": "YAML",
            ".yaml": "YAML",
            ".json": "JSON",
            ".xml": "XML",
            ".md": "Markdown",
        }
        return ext_map.get(file_ext, "Code")


class CodestralCLI:
    def __init__(self, api_key=None):
        # Allow API key to be passed directly (useful for testing)
        if api_key:
            self.api_key = api_key
        else:
            # Get API key from environment variable or configuration
            self.api_key = os.environ.get("MISTRAL_API_KEY")
            if not self.api_key:
                # Try to load from config file
                config_path = os.path.expanduser("~/.codestral/config.json")
                if os.path.exists(config_path):
                    try:
                        with open(config_path, "r") as f:
                            config = json.load(f)
                            self.api_key = config.get("api_key")
                    except (json.JSONDecodeError, IOError):
                        pass

        # Only exit if no API key found and not in testing mode
        if not self.api_key:
            print("❌ Error: Mistral API key not found!")
            print("Set it using one of these methods:")
            print("1. Environment variable: export MISTRAL_API_KEY='your-key'")
            print("2. Config file: ~/.codestral/config.json")
            print("3. Direct configuration in the code")
            sys.exit(1)

        self.base_url = "https://codestral.mistral.ai/v1"
        self.model = "codestral-latest"
        self.tools = CodestralTools(self)
        self.conversation_history = []

    def print_banner(self):
        """Print the enhanced CLI banner"""
        print("🚀 Codestral CLI v2.0")
        print("💡 AI-powered coding assistant with enhanced tools")
        print("🔗 Model: codestral-latest")
        print("🛠️  Type 'help' for available commands")
        print("─" * 60)

    def print_help(self):
        """Print help information"""
        print(
            """
🛠️  Available Commands:
        
📝 Basic Commands:
  help              - Show this help message
  clear             - Clear conversation history
  exit/quit/bye     - Exit the CLI
  
🔧 Developer Tools:
  /explain <cmd>    - Explain a shell command
  /suggest <task>   - Suggest commands for a task  
  /review <file>    - Review code in a file
  /analyze <file>   - Analyze a code file
  /commit           - Generate commit message from git diff
  /debug <error>    - Help debug an error message

💻 Interactive Features:
  Just type your question normally for general assistance
  Conversation history is maintained automatically
  
Examples:
  > /explain "find . -name '*.py' -exec grep -l 'import os' {} \\;"
  > /suggest "deploy a Python app to AWS"
  > /review myfile.py
  > /commit
  > How do I optimize this SQL query?
"""
        )

    def chat_completion(
        self, messages, max_tokens=2000, temperature=0.1, show_loader=True
    ):
        """Make a chat completion request to Codestral with optional loading indicator"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        data = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": 0.95,
        }

        loader = None
        try:
            if show_loader:
                loader = LoadingIndicator("🤖 Codestral thinking")
                loader.start()

            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=60,  # Increased timeout
            )

            if loader:
                loader.stop()

            if response.status_code != 200:
                raise Exception(f"API Error ({response.status_code}): {response.text}")

            result = response.json()
            return result["choices"][0]["message"]["content"]

        except requests.exceptions.Timeout:
            if loader:
                loader.stop()
            return "❌ Request timed out. Please try again with a shorter prompt."
        except requests.exceptions.ConnectionError:
            if loader:
                loader.stop()
            return "❌ Connection error. Please check your internet connection."
        except Exception as e:
            if loader:
                loader.stop()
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

                if user_input.lower() in ["exit", "quit", "bye"]:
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
            {"role": "user", "content": prompt},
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
        """,
    )

    parser.add_argument(
        "-p", "--prompt", type=str, help="Single prompt to send to Codestral"
    )

    parser.add_argument(
        "-c",
        "--code",
        type=str,
        help="Coding-focused prompt with enhanced system instructions",
    )

    parser.add_argument(
        "--max-tokens",
        type=int,
        default=2000,
        help="Maximum tokens in response (default: 2000)",
    )

    parser.add_argument("--version", action="version", version="Codestral CLI 1.0.0")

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
