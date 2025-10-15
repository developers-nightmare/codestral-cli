"""
Git-related tools for version control operations
"""

import subprocess
import os
from typing import List, Optional

from .base import BaseTool


class GitHelper(BaseTool):
    """General Git operations and advice"""

    @property
    def name(self) -> str:
        return "git"

    @property
    def description(self) -> str:
        return "Get help with Git commands and workflows"

    @property
    def arguments(self) -> List[dict]:
        return [
            {
                "name": "query",
                "type": "string",
                "description": "The Git-related question or task.",
                "required": False,
            }
        ]

    def execute(self, args: List[str]) -> str:
        if not args:
            return self._get_git_status_advice()

        query = " ".join(args)
        return self._get_git_advice(query)

    def _get_git_status_advice(self) -> str:
        """Analyze current git status and provide advice"""
        try:
            # Get git status
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                capture_output=True,
                text=True,
                cwd=os.getcwd(),
            )

            if result.returncode != 0:
                return "❌ Not in a git repository or git not available"

            status_output = result.stdout.strip()

            # Get branch info
            branch_result = subprocess.run(
                ["git", "branch", "--show-current"],
                capture_output=True,
                text=True,
                cwd=os.getcwd(),
            )
            current_branch = (
                branch_result.stdout.strip()
                if branch_result.returncode == 0
                else "unknown"
            )

            prompt = f"""Analyze this Git repository status and provide helpful advice:

Current branch: {current_branch}
Git status output:
{status_output or "Working tree clean"}

Please provide:
1. **Status Summary**: What's the current state of the repository
2. **Recommended Actions**: What should be done next
3. **Git Commands**: Specific commands to run
4. **Best Practices**: Relevant Git workflow advice
5. **Warnings**: Any potential issues to be aware of

Make suggestions based on the current state and common Git workflows."""

            return self.client.chat_completion([{"role": "user", "content": prompt}])

        except FileNotFoundError:
            return "❌ Git not found. Please install git first."
        except Exception as e:
            return f"❌ Error getting git status: {str(e)}"

    def _get_git_advice(self, query: str) -> str:
        """Get advice for specific git operations"""
        prompt = f"""Provide expert advice for this Git-related question or task:

"{query}"

Please provide:
1. **Direct Answer**: Clear explanation of the concept or solution
2. **Commands**: Exact Git commands to run (with explanations)
3. **Examples**: Practical examples with sample output
4. **Best Practices**: Recommended approaches and patterns
5. **Common Pitfalls**: What to avoid and why
6. **Alternative Approaches**: Different ways to achieve the same goal

Focus on practical, actionable advice with proper Git commands."""

        return self.client.chat_completion([{"role": "user", "content": prompt}])


class CommitMessageGenerator(BaseTool):
    """Generate conventional commit messages from git diff"""

    @property
    def name(self) -> str:
        return "commit"

    @property
    def description(self) -> str:
        return "Generate conventional commit messages from git diff"

    @property
    def arguments(self) -> List[dict]:
        return []

    @property
    def aliases(self) -> List[str]:
        return ["msg", "message"]

    def execute(self, args: List[str]) -> str:
        # Try to get git diff
        diff_text = self._get_git_diff()

        if not diff_text:
            return """❌ No changes found. Make sure you have:
1. Made changes to tracked files
2. Staged changes with 'git add'
3. Are in a git repository

💡 Try: git add . && codestral-cli /commit"""

        return self._generate_commit_message(diff_text)

    def _get_git_diff(self) -> Optional[str]:
        """Get git diff for staged or unstaged changes"""
        try:
            # Try staged changes first
            result = subprocess.run(
                ["git", "diff", "--cached"],
                capture_output=True,
                text=True,
                cwd=os.getcwd(),
            )

            if result.returncode == 0 and result.stdout.strip():
                return result.stdout

            # Fallback to unstaged changes
            result = subprocess.run(
                ["git", "diff"], capture_output=True, text=True, cwd=os.getcwd()
            )

            if result.returncode == 0:
                return result.stdout

        except FileNotFoundError:
            pass

        return None

    def _generate_commit_message(self, diff_text: str) -> str:
        """Generate commit message from diff"""
        # Truncate diff if too long
        truncated_diff = diff_text[:4000] if len(diff_text) > 4000 else diff_text

        prompt = f"""Based on this git diff, generate a high-quality commit message following conventional commit format:

```diff
{truncated_diff}
```

Requirements:
1. **Format**: Use conventional commits (type: description)
2. **Types**: feat, fix, docs, style, refactor, test, chore, ci, build, perf
3. **Description**: Clear, concise, present tense ("add" not "added")  
4. **Length**: Keep first line under 50 characters
5. **Body**: Add body for complex changes (optional)
6. **Breaking**: Note breaking changes if any

Examples:
- feat: add user authentication system
- fix: resolve memory leak in data processor  
- docs: update API documentation
- refactor: simplify error handling logic

Provide 2-3 commit message options, ranked by quality."""

        return self.client.chat_completion([{"role": "user", "content": prompt}])
