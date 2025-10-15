"""
Shell and command-line related tools
"""

from typing import List

from .base import BaseTool


class CommandExplainer(BaseTool):
    """Explain shell commands in detail"""

    @property
    def name(self) -> str:
        return "explain"

    @property
    def description(self) -> str:
        return "Explain shell commands and their components"

    @property
    def arguments(self) -> List[dict]:
        return [
            {
                "name": "command",
                "type": "string",
                "description": "The shell command to explain.",
                "required": True,
            }
        ]

    @property
    def aliases(self) -> List[str]:
        return ["exp"]

    def execute(self, args: List[str]) -> str:
        if not args:
            return "❌ Please provide a command to explain"

        command = " ".join(args)
        return self._explain_command(command)

    def _explain_command(self, command: str) -> str:
        """Explain a shell command in detail"""
        prompt = f"""Explain this shell command in comprehensive detail:

Command: `{command}`

Please provide:

🔍 **Overview**:
   - What the command does (high-level purpose)
   - When you would use it
   
⚙️ **Component Breakdown**:
   - Each part of the command explained
   - Flags and options detailed
   - Arguments and parameters
   
📋 **Example Output**:
   - What to expect when running this command
   - Sample output if applicable
   
⚠️ **Important Notes**:
   - Potential risks or side effects
   - Required permissions
   - Prerequisites or dependencies
   
🎯 **Usage Tips**:
   - Common variations
   - Related commands
   - Best practices
   
💡 **Examples**:
   - Similar commands for related tasks
   - How to modify for different use cases

Make the explanation clear for both beginners and experienced users."""

        return self.client.chat_completion([{"role": "user", "content": prompt}])


class CommandSuggester(BaseTool):
    """Suggest shell commands for accomplishing tasks"""

    @property
    def name(self) -> str:
        return "suggest"

    @property
    def description(self) -> str:
        return "Suggest shell commands to accomplish specific tasks"

    @property
    def arguments(self) -> List[dict]:
        return [
            {
                "name": "task",
                "type": "string",
                "description": "The task to accomplish.",
                "required": True,
            }
        ]

    @property
    def aliases(self) -> List[str]:
        return ["sug", "cmd"]

    def execute(self, args: List[str]) -> str:
        if not args:
            return "❌ Please describe what task you want to accomplish"

        task_description = " ".join(args)
        return self._suggest_commands(task_description)

    def _suggest_commands(self, task: str) -> str:
        """Suggest commands for accomplishing a task"""
        prompt = f"""Suggest shell commands to accomplish this task:

Task: "{task}"

Please provide:

🚀 **Primary Solution**:
   - The best/recommended command(s)
   - Step-by-step if multiple commands needed
   - Clear explanation of what each does
   
🔄 **Alternative Approaches**:
   - Different ways to achieve the same goal
   - Pros and cons of each approach
   - When to use which method
   
📋 **Prerequisites**:
   - Required tools or software
   - Permissions needed
   - Setup steps if necessary
   
💻 **Copy-Paste Ready**:
   ```bash
   # Provide actual commands here
   ```
   
⚠️ **Safety Notes**:
   - Potential risks to be aware of
   - How to test safely
   - Backup recommendations if applicable
   
🎯 **Examples**:
   - Practical examples with sample input/output
   - Common variations for different scenarios
   
💡 **Pro Tips**:
   - Efficiency improvements
   - Related commands that might be useful
   - Automation possibilities

Focus on practical, tested solutions that work across common Unix/Linux systems."""

        return self.client.chat_completion([{"role": "user", "content": prompt}])
