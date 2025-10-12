"""
Conversation history management
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import json
from pathlib import Path


class ConversationManager:
    """Manages conversation history and context"""
    
    def __init__(self, max_history: int = 10, save_history: bool = True):
        self.max_history = max_history
        self.save_history = save_history
        self.conversation: List[Dict[str, Any]] = []
        self.history_file = Path.home() / ".codestral" / "conversation_history.json"
        
        if save_history:
            self._load_history()
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None) -> None:
        """
        Add a message to the conversation
        
        Args:
            role: Message role ('user', 'assistant', 'system')
            content: Message content
            metadata: Optional metadata (timestamp, tool used, etc.)
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
        }
        
        if metadata:
            message.update(metadata)
        
        self.conversation.append(message)
        
        # Trim conversation if it exceeds max history
        if len(self.conversation) > self.max_history:
            # Keep system messages and trim user/assistant pairs
            system_msgs = [msg for msg in self.conversation if msg["role"] == "system"]
            other_msgs = [msg for msg in self.conversation if msg["role"] != "system"]
            
            # Keep the most recent messages
            keep_count = self.max_history - len(system_msgs)
            if keep_count > 0:
                other_msgs = other_msgs[-keep_count:]
            
            self.conversation = system_msgs + other_msgs
        
        if self.save_history:
            self._save_history()
    
    def get_conversation(self, include_system: bool = True) -> List[Dict[str, str]]:
        """
        Get conversation formatted for API calls
        
        Args:
            include_system: Whether to include system messages
            
        Returns:
            List of messages formatted for API
        """
        messages = []
        for msg in self.conversation:
            if not include_system and msg["role"] == "system":
                continue
            
            # Only include role and content for API
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        return messages
    
    def clear_conversation(self) -> None:
        """Clear the current conversation"""
        self.conversation = []
        if self.save_history:
            self._save_history()
    
    def get_last_n_messages(self, n: int, include_system: bool = False) -> List[Dict[str, str]]:
        """Get the last n messages"""
        messages = self.get_conversation(include_system=include_system)
        return messages[-n:] if n > 0 else messages
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get a summary of the current conversation"""
        total_messages = len(self.conversation)
        user_messages = len([msg for msg in self.conversation if msg["role"] == "user"])
        assistant_messages = len([msg for msg in self.conversation if msg["role"] == "assistant"])
        system_messages = len([msg for msg in self.conversation if msg["role"] == "system"])
        
        return {
            "total_messages": total_messages,
            "user_messages": user_messages,
            "assistant_messages": assistant_messages,
            "system_messages": system_messages,
            "started": self.conversation[0]["timestamp"] if self.conversation else None,
            "last_activity": self.conversation[-1]["timestamp"] if self.conversation else None,
        }
    
    def export_conversation(self, file_path: Optional[str] = None) -> str:
        """
        Export conversation to a file
        
        Args:
            file_path: Optional path to save to, defaults to timestamped file
            
        Returns:
            Path to the exported file
        """
        if not file_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = f"codestral_conversation_{timestamp}.json"
        
        export_data = {
            "exported_at": datetime.now().isoformat(),
            "summary": self.get_conversation_summary(),
            "conversation": self.conversation
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2)
        
        return file_path
    
    def import_conversation(self, file_path: str) -> None:
        """
        Import conversation from a file
        
        Args:
            file_path: Path to the file to import
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if "conversation" in data:
            self.conversation = data["conversation"]
            if self.save_history:
                self._save_history()
    
    def _load_history(self) -> None:
        """Load conversation history from file"""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.conversation = data.get("conversation", [])
            except (json.JSONDecodeError, IOError):
                # If history file is corrupted, start fresh
                self.conversation = []
    
    def _save_history(self) -> None:
        """Save conversation history to file"""
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            data = {
                "last_saved": datetime.now().isoformat(),
                "conversation": self.conversation
            }
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
        except IOError:
            # Silently fail if we can't save history
            pass
    
    def search_conversation(self, query: str, case_sensitive: bool = False) -> List[Dict[str, Any]]:
        """
        Search for messages containing a query string
        
        Args:
            query: String to search for
            case_sensitive: Whether search should be case sensitive
            
        Returns:
            List of matching messages with context
        """
        results = []
        search_query = query if case_sensitive else query.lower()
        
        for i, msg in enumerate(self.conversation):
            content = msg["content"] if case_sensitive else msg["content"].lower()
            
            if search_query in content:
                results.append({
                    "index": i,
                    "message": msg,
                    "context_before": self.conversation[max(0, i-1):i],
                    "context_after": self.conversation[i+1:min(len(self.conversation), i+2)],
                })
        
        return results