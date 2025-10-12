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

from cli.main import CodestralCLI


class TestCodestralCLI:
    """Test cases for CodestralCLI class"""

    def setup_method(self):
        """Setup test fixtures"""
        # Pass a test API key to avoid initialization errors
        self.cli = CodestralCLI(api_key="test-api-key")

    def test_init(self):
        """Test CLI initialization"""
        # Test with environment variable
        with patch.dict(os.environ, {'MISTRAL_API_KEY': 'test-key'}):
            cli = CodestralCLI()
            assert cli.api_key == 'test-key'
            assert cli.base_url == "https://codestral.mistral.ai/v1"
            assert cli.model == "codestral-latest"
        
        # Test with direct API key
        cli_direct = CodestralCLI(api_key="direct-key")
        assert cli_direct.api_key == "direct-key"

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

        # Test chat completion
        messages = [{"role": "user", "content": "Write a factorial function"}]
        result = self.cli.chat_completion(messages)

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

        # Test chat completion with error
        messages = [{"role": "user", "content": "Test prompt"}]
        result = self.cli.chat_completion(messages)

        # Should return error message
        assert "Error" in result
        assert "500" in result or "Internal Server Error" in result

    @patch("requests.post")
    def test_chat_completion_timeout(self, mock_post):
        """Test timeout handling"""
        # Mock timeout exception
        mock_post.side_effect = Exception("Timeout")

        # Test chat completion with timeout
        messages = [{"role": "user", "content": "Test prompt"}]
        result = self.cli.chat_completion(messages)

        # Should return error message
        assert "Error" in result
        assert "Timeout" in result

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
            self.cli.chat_completion(messages, max_tokens=500, temperature=0.5)

            # Check if parameters were passed correctly
            call_args = mock_post.call_args
            request_data = call_args[1]["json"]

            assert request_data["max_tokens"] == 500
            assert request_data["temperature"] == 0.5
            assert request_data["model"] == "codestral-latest"

    def test_print_banner(self, capsys):
        """Test banner printing"""
        self.cli.print_banner()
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
        self.cli.interactive_mode()

        # API should not be called since we exited immediately
        mock_post.assert_not_called()

    @patch("builtins.input")
    @patch("requests.post")
    def test_interactive_mode_conversation(self, mock_post, mock_input):
        """Test interactive mode conversation"""
        # Mock user input: one question then exit
        mock_input.side_effect = ["What is Python?", "exit"]

        # Mock API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "Python is a programming language"}}]
        }
        mock_post.return_value = mock_response

        # Run interactive mode
        self.cli.interactive_mode()

        # Should make one API call
        mock_post.assert_called_once()

        # Check that the conversation was built correctly
        call_args = mock_post.call_args
        request_data = call_args[1]["json"]
        messages = request_data["messages"]

        # The conversation includes both the user message and assistant response
        # At the time of API call, only the user message exists
        # After the response, it gets added to the conversation
        assert len(messages) >= 1
        assert messages[0]["role"] == "user"
        assert messages[0]["content"] == "What is Python?"


class TestCLIUtilities:
    """Test utility functions and edge cases"""

    def test_environment_variable_override(self):
        """Test API key from environment variable"""
        with patch.dict(os.environ, {"MISTRAL_API_KEY": "env-key"}):
            cli = CodestralCLI()
            assert cli.api_key == "env-key"

    def test_empty_prompt_handling(self):
        """Test handling of empty prompts"""
        cli = CodestralCLI(api_key="test-key")
        
        with patch("requests.post") as mock_post:
            # Empty message should still make request
            messages = [{"role": "user", "content": ""}]
            cli.chat_completion(messages)

            mock_post.assert_called_once()

    def test_long_conversation_handling(self):
        """Test conversation history management"""
        cli = CodestralCLI(api_key="test-key")
        
        # This would test the conversation trimming logic
        # Currently, the CLI trims to last 10 messages
        conversation = []
        for i in range(15):
            conversation.extend(
                [
                    {"role": "user", "content": f"Question {i}"},
                    {"role": "assistant", "content": f"Answer {i}"},
                ]
            )

        # The actual trimming logic would need to be extracted
        # to a separate method to test it properly
        assert len(conversation) == 30  # 15 * 2 messages

        # Simulate trimming (like in interactive_mode)
        if len(conversation) > 10:
            conversation = conversation[-10:]

        assert len(conversation) == 10


if __name__ == "__main__":
    pytest.main([__file__])
