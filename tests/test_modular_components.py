#!/usr/bin/env python3
"""
Tests for modular components of Codestral CLI
"""

import pytest
import sys
import os
from unittest.mock import patch, MagicMock

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from codestral_cli.core.config import ConfigManager
from codestral_cli.core.exceptions import ConfigError, APIError, NetworkError
from codestral_cli.utils.file_handler import FileHandler
from codestral_cli.utils.conversation import ConversationManager
from codestral_cli.ui.loader import LoadingIndicator
from codestral_cli.ui.formatter import ResponseFormatter


class TestConfigManager:
    """Test configuration management"""

    def test_default_config(self):
        """Test default configuration values"""
        config = ConfigManager()
        assert config.model == "codestral-latest"
        assert config.base_url == "https://codestral.mistral.ai/v1"
        assert config.timeout == 60
        assert config.max_tokens == 2000
        assert config.temperature == 0.1

    def test_environment_override(self):
        """Test environment variable override"""
        with patch.dict(
            os.environ,
            {
                "MISTRAL_API_KEY": "test-env-key",
                "MISTRAL_MODEL": "custom-model",
                "MISTRAL_BASE_URL": "https://custom.url",
            },
        ):
            config = ConfigManager()
            assert config.api_key == "test-env-key"
            assert config.model == "custom-model"
            assert config.base_url == "https://custom.url"

    def test_config_validation(self):
        """Test configuration validation"""
        config = ConfigManager()
        # Should raise error when no API key is set
        with pytest.raises(ConfigError):
            config.validate()

        # Should not raise error when API key is set
        config.set("api_key", "test-key")
        config.validate()  # Should not raise

    def test_config_get_set(self):
        """Test config get/set methods"""
        config = ConfigManager()
        config.set("custom_key", "custom_value")
        assert config.get("custom_key") == "custom_value"
        assert config.get("non_existent", "default") == "default"


class TestFileHandler:
    """Test file handling utilities"""

    def test_language_detection(self):
        """Test programming language detection"""
        test_cases = [
            ("main.py", "Python"),
            ("app.js", "JavaScript"),
            ("component.tsx", "TypeScript"),
            ("main.go", "Go"),
            ("main.rs", "Rust"),
            ("app.java", "Java"),
            ("script.sh", "Shell"),
            ("style.css", "CSS"),
            ("config.yml", "YAML"),
            ("data.json", "JSON"),
            ("README.md", "Markdown"),
            ("unknown.xyz", "Text"),
        ]

        for filename, expected in test_cases:
            assert FileHandler.detect_language(filename) == expected

    def test_format_size(self):
        """Test file size formatting"""
        assert "1.0 B" in FileHandler._format_size(1)
        assert "1.0 KB" in FileHandler._format_size(1024)
        assert "1.0 MB" in FileHandler._format_size(1024 * 1024)
        assert "1.0 GB" in FileHandler._format_size(1024 * 1024 * 1024)

    def test_file_info(self):
        """Test file information gathering"""
        # Test with this test file
        info = FileHandler.get_file_info(__file__)
        assert info["name"] == "test_modular_components.py"
        assert info["language"] == "Python"
        assert info["extension"] == ".py"
        assert "size" in info

    @patch("builtins.open", side_effect=FileNotFoundError)
    def test_read_nonexistent_file(self, mock_open):
        """Test reading non-existent file"""
        with pytest.raises(FileNotFoundError):
            FileHandler.read_file("nonexistent.txt")


class TestConversationManager:
    """Test conversation history management"""

    def test_add_message(self):
        """Test adding messages to conversation"""
        conv = ConversationManager(
            max_history=10, save_history=False
        )  # Disable history saving for test
        conv.add_message("user", "Hello")
        conv.add_message("assistant", "Hi there!")

        conversation = conv.get_conversation()
        assert len(conversation) == 2
        assert conversation[0]["role"] == "user"
        assert conversation[1]["role"] == "assistant"

    def test_conversation_limit(self):
        """Test conversation history limit"""
        conv = ConversationManager(max_history=3)

        # Add more messages than the limit
        for i in range(5):
            conv.add_message("user", f"Message {i}")

        conversation = conv.get_conversation()
        assert len(conversation) <= 3

    def test_clear_conversation(self):
        """Test clearing conversation"""
        conv = ConversationManager()
        conv.add_message("user", "Test")
        conv.clear_conversation()

        assert len(conv.get_conversation()) == 0

    def test_conversation_summary(self):
        """Test conversation summary"""
        conv = ConversationManager()
        conv.add_message("user", "Question 1")
        conv.add_message("assistant", "Answer 1")
        conv.add_message("user", "Question 2")

        summary = conv.get_conversation_summary()
        assert summary["total_messages"] == 3
        assert summary["user_messages"] == 2
        assert summary["assistant_messages"] == 1

    def test_search_conversation(self):
        """Test conversation search"""
        conv = ConversationManager()
        conv.add_message("user", "How do I use Python?")
        conv.add_message("assistant", "Python is a programming language...")
        conv.add_message("user", "What about JavaScript?")

        results = conv.search_conversation("Python")
        assert len(results) == 2  # Found in both question and answer


class TestLoadingIndicator:
    """Test loading indicator functionality"""

    def test_indicator_initialization(self):
        """Test loading indicator initialization"""
        loader = LoadingIndicator("Custom message")
        assert loader.message == "Custom message"
        assert not loader.is_running
        assert loader.thread is None

    def test_spinner_options(self):
        """Test different spinner options"""
        loader = LoadingIndicator("Test", LoadingIndicator.SPINNER_BASIC)
        assert loader.spinner == LoadingIndicator.SPINNER_BASIC

    def test_context_manager(self):
        """Test context manager interface"""
        with LoadingIndicator("Test") as loader:
            assert loader.is_running
        assert not loader.is_running

    def test_update_message(self):
        """Test updating loader message"""
        loader = LoadingIndicator("Initial")
        loader.update_message("Updated")
        assert loader.message == "Updated"


class TestResponseFormatter:
    """Test response formatting utilities"""

    def test_format_code_blocks(self):
        """Test code block formatting"""
        text = "```python\nprint('hello')\n```"
        formatted = ResponseFormatter.format_code_blocks(text)
        assert "Code python" in formatted

        # Test with closing pattern that matches the regex
        text_with_closing = "```python\nprint('hello')\n```\n"
        formatted_with_closing = ResponseFormatter.format_code_blocks(text_with_closing)
        assert "Code python" in formatted_with_closing

    def test_format_response(self):
        """Test response formatting with prefix"""
        response = "This is a test response"
        formatted = ResponseFormatter.format_response(response)
        assert formatted.startswith("🤖")

    def test_truncate_text(self):
        """Test text truncation"""
        long_text = "a" * 1000
        truncated = ResponseFormatter.truncate_text(long_text, 100)
        assert len(truncated) <= 103  # 100 + "..." = 103
        assert truncated.endswith("...")

    def test_highlight_keywords(self):
        """Test keyword highlighting"""
        text = "This is a test with keywords"
        highlighted = ResponseFormatter.highlight_keywords(text, ["test", "keywords"])
        assert "[test]" in highlighted
        assert "[keywords]" in highlighted

    def test_format_file_path(self):
        """Test file path formatting"""
        formatted = ResponseFormatter.format_file_path("path/to/file.py")
        assert formatted.startswith("📄")

    def test_format_command(self):
        """Test command formatting"""
        formatted = ResponseFormatter.format_command("ls -la")
        assert formatted.startswith("$")

    def test_create_section(self):
        """Test section creation"""
        section = ResponseFormatter.create_section("Title", "Content", 20)
        assert "Title" in section
        assert "Content" in section
        assert "─" * 20 in section

    def test_format_list_items(self):
        """Test list formatting"""
        items = ["Item 1", "Item 2", "Item 3"]
        formatted = ResponseFormatter.format_list_items(items)
        assert "• Item 1" in formatted
        assert "• Item 2" in formatted

    def test_extract_code_blocks(self):
        """Test code block extraction"""
        text = "```python\nprint('hello')\n```\n\nSome text\n\n```javascript\nconsole.log('hi');\n```"
        blocks = ResponseFormatter.extract_code_blocks(text)

        assert len(blocks) == 2
        assert blocks[0][0] == "python"
        assert "print('hello')" in blocks[0][1]
        assert blocks[1][0] == "javascript"
        assert "console.log('hi')" in blocks[1][1]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
