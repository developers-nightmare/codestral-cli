"""
Core API client for Codestral
"""

import requests
from typing import List, Dict, Any, Optional

from .config import ConfigManager
from .exceptions import APIError, NetworkError, ValidationError


class CodestralClient:
    """Core client for Codestral API interactions"""

    def __init__(
        self, api_key: Optional[str] = None, config: Optional[ConfigManager] = None
    ):
        self.config = config or ConfigManager()

        if api_key:
            self.config.set("api_key", api_key)

        self.config.validate()

    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs,
    ) -> str:
        """
        Make a chat completion request to Codestral

        Args:
            messages: List of message dictionaries with 'role' and 'content'
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional API parameters

        Returns:
            Response content as string

        Raises:
            APIError: If API request fails
            NetworkError: If network request fails
            ValidationError: If input validation fails
        """
        self._validate_messages(messages)

        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }

        data = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": max_tokens or self.config.max_tokens,
            "temperature": temperature or self.config.temperature,
            "top_p": kwargs.get("top_p", 0.95),
        }

        # Add any additional parameters
        data.update({k: v for k, v in kwargs.items() if k not in data})

        try:
            response = requests.post(
                f"{self.config.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=self.config.timeout,
            )

            if response.status_code != 200:
                raise APIError(
                    f"API request failed",
                    status_code=response.status_code,
                    response_text=response.text,
                )

            result = response.json()

            if "choices" not in result or not result["choices"]:
                raise APIError("Invalid API response: no choices returned")

            return result["choices"][0]["message"]["content"]

        except requests.exceptions.Timeout:
            raise NetworkError("Request timed out. Please try again.")
        except requests.exceptions.ConnectionError:
            raise NetworkError(
                "Connection error. Please check your internet connection."
            )
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Network error: {str(e)}")
        except (KeyError, IndexError) as e:
            raise APIError(f"Invalid API response format: {str(e)}")

    def _validate_messages(self, messages: List[Dict[str, str]]) -> None:
        """Validate message format"""
        if not messages:
            raise ValidationError("Messages list cannot be empty")

        for i, message in enumerate(messages):
            if not isinstance(message, dict):
                raise ValidationError(f"Message {i} must be a dictionary")

            if "role" not in message or "content" not in message:
                raise ValidationError(
                    f"Message {i} must have 'role' and 'content' fields"
                )

            if message["role"] not in ["system", "user", "assistant"]:
                raise ValidationError(
                    f"Message {i} has invalid role: {message['role']}"
                )
            
            # Validate content is not empty for user messages
            if message["role"] == "user":
                content = message.get("content", "")
                if not content or not content.strip():
                    raise ValidationError(
                        f"Message {i}: User message content cannot be empty"
                    )
                
                # Check for minimum meaningful content
                cleaned_content = content.strip()
                if len(cleaned_content) < 1:
                    raise ValidationError(
                        f"Message {i}: User message too short"
                    )
                
                # Check that content contains at least one alphanumeric character
                if not any(c.isalnum() for c in cleaned_content):
                    raise ValidationError(
                        f"Message {i}: User message must contain at least some text or numbers"
                    )

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        return {
            "model": self.config.model,
            "base_url": self.config.base_url,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
        }
