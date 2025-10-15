"""
Debugging and error analysis tools
"""

from typing import List, Optional

from .base import BaseTool


class ErrorDebugger(BaseTool):
    """Help debug errors and exceptions"""

    @property
    def name(self) -> str:
        return "debug"

    @property
    def description(self) -> str:
        return "Analyze and help debug error messages and exceptions"

    @property
    def arguments(self) -> List[dict]:
        return [
            {
                "name": "error_message",
                "type": "string",
                "description": "The error message to debug.",
                "required": True,
            },
            {
                "name": "code_context",
                "type": "string",
                "description": "Optional code context related to the error.",
                "required": False,
            },
        ]

    @property
    def aliases(self) -> List[str]:
        return ["error", "bug"]

    def execute(self, args: List[str]) -> str:
        if not args:
            return """❌ Please provide an error message to debug.

Examples:
  /debug "TypeError: 'str' object is not callable"  
  /debug "fatal: not a git repository"
  /debug "ImportError: No module named 'requests'"
  
You can also include code context for better analysis."""

        error_message = " ".join(args)
        return self._debug_error(error_message)

    def _debug_error(
        self, error_message: str, code_context: Optional[str] = None
    ) -> str:
        """Debug an error message with optional context"""

        context_part = ""
        if code_context:
            context_part = f"""

Code context:
```
{code_context}
```"""

        prompt = f"""Help debug this error and provide a comprehensive solution:

Error message: 
```
{error_message}
```{context_part}

Please provide:

🔍 **Error Analysis**:
   - What this error means in plain English
   - What typically causes this type of error
   - Which part of the system/code is affected
   
🎯 **Root Cause**:
   - Most likely cause(s) based on the error message
   - How to identify the exact source
   - What to look for in the code/environment
   
🛠️ **Solutions**:
   - Step-by-step fix instructions
   - Multiple approaches if applicable
   - Code examples showing the correction
   
✅ **Verification**:
   - How to test that the fix worked
   - What to check to confirm resolution
   - Signs that indicate the problem is solved
   
🚀 **Prevention**:
   - How to avoid this error in the future
   - Best practices to prevent similar issues
   - Tools or techniques for early detection
   
💡 **Related Issues**:
   - Similar errors to watch out for
   - Connected problems that might occur
   - Additional improvements to consider

Provide practical, actionable solutions with clear examples."""

        return self.client.chat_completion([{"role": "user", "content": prompt}])
