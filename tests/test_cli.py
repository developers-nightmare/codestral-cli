#!/usr/bin/env python3
"""
Tests for the Codestral CLI module
"""

import pytest
import sys
import os
from unittest.mock import patch, MagicMock

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Import from new modular structure
from codestral_cli.core.cli import CodestralCLI
from codestral_cli.core.client import CodestralClient
from codestral_cli.core.config import ConfigManager


class TestCodestralCLI:
    """Test cases for CodestralCLI class"""

    def setup_method(self):
        """Setup test fixtures"""
        # Create a config with test API key
        config = ConfigManager()
        config.set("api_key", "test-api-key")
        self.cli = CodestralCLI(config=config)

    def test_init(self):
        """Test CLI initialization"""
        # Test with environment variable
        with patch.dict(os.environ, {"MISTRAL_API_KEY": "test-key"}):
            cli = CodestralCLI()
            assert cli.config.api_key == "test-key"
            assert cli.config.base_url == "https://codestral.mistral.ai/v1"
            assert cli.config.model == "codestral-latest"

        # Test with direct API key
        config_direct = ConfigManager()
        config_direct.set("api_key", "direct-key")
        cli_direct = CodestralCLI(config=config_direct)
        assert cli_direct.config.api_key == "direct-key"

    @patch("requests.post")
    def test_chat_completion_success(self, mock_post):
        """Test successful chat completion"""
        # Mock successful API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "content": "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n-1)"
                    }
                }
            ]
        }
        mock_post.return_value = mock_response

        # Test chat completion through client
        messages = [{"role": "user", "content": "Write a factorial function"}]
        result = self.cli.client.chat_completion(messages)

        # Assertions
        assert "factorial" in result
        assert "def factorial(n)" in result
        mock_post.assert_called_once()

    @patch("requests.post")
    def test_chat_completion_api_error(self, mock_post):
        """Test API error handling"""
        # Mock API error response
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        mock_post.return_value = mock_response

        # Test chat completion with error - should raise APIError
        from codestral_cli.core.exceptions import APIError

        messages = [{"role": "user", "content": "Test prompt"}]

        with pytest.raises(APIError):
            self.cli.client.chat_completion(messages)

    @patch("requests.post")
    def test_chat_completion_timeout(self, mock_post):
        """Test timeout handling"""
        # Mock timeout exception
        import requests

        mock_post.side_effect = requests.exceptions.Timeout()

        # Test chat completion with timeout - should raise NetworkError
        from codestral_cli.core.exceptions import NetworkError

        messages = [{"role": "user", "content": "Test prompt"}]

        with pytest.raises(NetworkError):
            self.cli.client.chat_completion(messages)

    def test_chat_completion_parameters(self):
        """Test chat completion parameter handling"""
        with patch("requests.post") as mock_post:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{"message": {"content": "test response"}}]
            }
            mock_post.return_value = mock_response

            # Test with custom parameters
            messages = [{"role": "user", "content": "test"}]
            self.cli.client.chat_completion(messages, max_tokens=500, temperature=0.5)

            # Check if parameters were passed correctly
            call_args = mock_post.call_args
            request_data = call_args[1]["json"]

            assert request_data["max_tokens"] == 500
            assert request_data["temperature"] == 0.5
            assert request_data["model"] == "codestral-latest"

    def test_print_banner(self, capsys):
        """Test banner printing"""
        self.cli.banner_printer.print_main_banner()
        captured = capsys.readouterr()

        assert "Codestral CLI" in captured.out
        assert "codestral-latest" in captured.out

    @patch("builtins.input")
    @patch("requests.post")
    def test_interactive_mode_exit(self, mock_post, mock_input):
        """Test interactive mode exit"""
        # Mock user input to exit
        mock_input.side_effect = ["exit"]

        # Mock API response (shouldn't be called)
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "response"}}]
        }
        mock_post.return_value = mock_response

        # Should exit without making API calls
        self.cli.run_interactive()

        # API should not be called since we exited immediately
        mock_post.assert_not_called()

    @patch("builtins.input")
    @patch("requests.post")
    def test_single_prompt_mode(self, mock_post, mock_input):
        """Test single prompt mode"""
        # Mock API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "Python is a programming language"}}]
        }
        mock_post.return_value = mock_response

        # Run single prompt mode
        self.cli.run_single_prompt("What is Python?")

        # Should make one API call
        mock_post.assert_called_once()

        # Check that the message was sent correctly
        call_args = mock_post.call_args
        request_data = call_args[1]["json"]
        messages = request_data["messages"]

        assert len(messages) == 1
        assert messages[0]["role"] == "user"
        assert messages[0]["content"] == "What is Python?"


class TestCLIUtilities:
    """Test utility functions and edge cases"""

    def test_environment_variable_override(self):
        """Test API key from environment variable"""
        with patch.dict(os.environ, {"MISTRAL_API_KEY": "env-key"}):
            cli = CodestralCLI()
            assert cli.config.api_key == "env-key"

    def test_config_manager(self):
        """Test configuration management"""
        config = ConfigManager()
        config.set("api_key", "test-key")

        assert config.get("api_key") == "test-key"
        assert config.model == "codestral-latest"
        assert config.timeout == 60

    def test_conversation_manager(self):
        """Test conversation history management"""
        from codestral_cli.utils.conversation import ConversationManager

        conv_manager = ConversationManager(max_history=5)

        # Add messages
        for i in range(10):
            conv_manager.add_message("user", f"Question {i}")
            conv_manager.add_message("assistant", f"Answer {i}")

        # Should be trimmed to max_history
        conversation = conv_manager.get_conversation()
        assert len(conversation) <= 10  # 5 pairs max

    def test_file_handler(self):
        """Test file handling utilities"""
        from codestral_cli.utils.file_handler import FileHandler

        # Test language detection
        assert FileHandler.detect_language("test.py") == "Python"
        assert FileHandler.detect_language("test.js") == "JavaScript"
        assert FileHandler.detect_language("test.unknown") == "Text"

    def test_tool_manager(self):
        """Test tool system"""
        config = ConfigManager()
        config.set("api_key", "test-key")
        client = CodestralClient(config=config)

        from codestral_cli.tools.base import ToolManager

        tool_manager = ToolManager(client)

        # Check that tools are registered
        tools = tool_manager.list_tools()
        assert "analyze" in tools
        assert "review" in tools
        assert "commit" in tools

    def test_loading_indicator(self):
        """Test loading indicator"""
        from codestral_cli.ui.loader import LoadingIndicator

        loader = LoadingIndicator("Test message")
        assert loader.message == "Test message"
        assert not loader.is_running

        # Test start/stop (basic functionality)
        loader.start()
        assert loader.is_running
        loader.stop()
        assert not loader.is_running


class TestNewModularComponents:
    """Test new modular components"""

    def test_client_initialization(self):
        """Test CodestralClient initialization"""
        config = ConfigManager()
        config.set("api_key", "test-key")

        client = CodestralClient(config=config)
        model_info = client.get_model_info()

        assert model_info["model"] == "codestral-latest"
        assert model_info["base_url"] == "https://codestral.mistral.ai/v1"

    def test_banner_printer(self):
        """Test banner printing utilities"""
        from codestral_cli.ui.banner import BannerPrinter

        # Test that methods exist and can be called
        BannerPrinter.print_success("Test message")
        BannerPrinter.print_error("Test error")
        BannerPrinter.print_info("Test info")

    def test_response_formatter(self):
        """Test response formatting"""
        from codestral_cli.ui.formatter import ResponseFormatter

        test_text = "```python\nprint('hello')\n```"
        formatted = ResponseFormatter.format_code_blocks(test_text)

        assert "Code python" in formatted

        # Test other formatting methods
        formatted_response = ResponseFormatter.format_response("Test response")
        assert "🤖 Test response" in formatted_response


if __name__ == "__main__":
    pytest.main([__file__])
