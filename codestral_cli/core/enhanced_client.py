"""
Enhanced Codestral API client with native function calling and streaming support
"""

import requests
import json
from typing import List, Dict, Any, Optional, Generator, Callable
from .config import ConfigManager
from .exceptions import APIError, NetworkError, ValidationError


class EnhancedCodestralClient:
    """Enhanced client with native Codestral function calling and streaming"""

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
        Standard chat completion (backwards compatible)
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

    def chat_completion_with_tools(
        self,
        messages: List[Dict[str, str]],
        tools: List[Dict[str, Any]],
        tool_choice: str = "auto",
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Enhanced chat completion with function calling support
        
        Args:
            messages: List of message dictionaries
            tools: List of function definitions in Codestral schema format
            tool_choice: "auto", "none", or specific tool name
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional API parameters
            
        Returns:
            Complete API response including tool calls if any
        """
        self._validate_messages(messages)
        self._validate_tools(tools)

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
            "tools": tools,
            "tool_choice": tool_choice,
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
                    f"Function calling API request failed",
                    status_code=response.status_code,
                    response_text=response.text,
                )

            result = response.json()

            if "choices" not in result or not result["choices"]:
                raise APIError("Invalid function calling response: no choices returned")

            return result

        except requests.exceptions.Timeout:
            raise NetworkError("Function calling request timed out. Please try again.")
        except requests.exceptions.ConnectionError:
            raise NetworkError(
                "Connection error during function calling. Please check your internet connection."
            )
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Network error during function calling: {str(e)}")
        except (KeyError, IndexError) as e:
            raise APIError(f"Invalid function calling response format: {str(e)}")

    def chat_completion_stream(
        self,
        messages: List[Dict[str, str]],
        callback: Callable[[str, bool], None],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs,
    ) -> bool:
        """
        Streaming chat completion
        
        Args:
            messages: List of message dictionaries
            callback: Callback function(content, is_done)
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional API parameters
            
        Returns:
            True if streaming completed successfully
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
            "stream": True,
        }

        # Add any additional parameters
        data.update({k: v for k, v in kwargs.items() if k not in data})

        try:
            response = requests.post(
                f"{self.config.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=self.config.timeout,
                stream=True,
            )

            if response.status_code != 200:
                raise APIError(
                    f"Streaming API request failed",
                    status_code=response.status_code,
                    response_text=response.text,
                )

            return self._process_stream(response, callback)

        except requests.exceptions.Timeout:
            raise NetworkError("Streaming request timed out.")
        except requests.exceptions.ConnectionError:
            raise NetworkError("Connection error during streaming.")
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Network error during streaming: {str(e)}")

    def chat_completion_stream_with_tools(
        self,
        messages: List[Dict[str, str]],
        tools: List[Dict[str, Any]],
        callback: Callable[[Dict[str, Any]], None],
        tool_choice: str = "auto",
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs,
    ) -> bool:
        """
        Streaming chat completion with function calling
        
        Args:
            messages: List of message dictionaries
            tools: List of function definitions
            callback: Callback function(chunk_data)
            tool_choice: Tool selection strategy
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional API parameters
            
        Returns:
            True if streaming completed successfully
        """
        self._validate_messages(messages)
        self._validate_tools(tools)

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
            "tools": tools,
            "tool_choice": tool_choice,
            "stream": True,
        }

        # Add any additional parameters
        data.update({k: v for k, v in kwargs.items() if k not in data})

        try:
            response = requests.post(
                f"{self.config.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=self.config.timeout,
                stream=True,
            )

            if response.status_code != 200:
                raise APIError(
                    f"Streaming function calling request failed",
                    status_code=response.status_code,
                    response_text=response.text,
                )

            return self._process_stream_with_tools(response, callback)

        except requests.exceptions.Timeout:
            raise NetworkError("Streaming function calling request timed out.")
        except requests.exceptions.ConnectionError:
            raise NetworkError("Connection error during streaming function calling.")
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Network error during streaming function calling: {str(e)}")

    def _process_stream(self, response: requests.Response, callback: Callable) -> bool:
        """Process streaming response"""
        try:
            for line in response.iter_lines():
                if line:
                    line_text = line.decode('utf-8').strip()
                    
                    if line_text.startswith('data: '):
                        data_text = line_text[6:]
                        
                        if data_text == '[DONE]':
                            callback("", True)  # Signal completion
                            return True
                            
                        try:
                            chunk = json.loads(data_text)
                            choices = chunk.get('choices', [])
                            
                            if choices:
                                delta = choices[0].get('delta', {})
                                content = delta.get('content', '')
                                
                                if content:
                                    callback(content, False)
                                    
                        except json.JSONDecodeError:
                            continue  # Skip malformed chunks
                            
            return True
            
        except Exception as e:
            raise APIError(f"Stream processing error: {str(e)}")

    def _process_stream_with_tools(self, response: requests.Response, callback: Callable) -> bool:
        """Process streaming response with tool calls"""
        try:
            for line in response.iter_lines():
                if line:
                    line_text = line.decode('utf-8').strip()
                    
                    if line_text.startswith('data: '):
                        data_text = line_text[6:]
                        
                        if data_text == '[DONE]':
                            callback({"type": "done"})
                            return True
                            
                        try:
                            chunk = json.loads(data_text)
                            choices = chunk.get('choices', [])
                            
                            if choices:
                                delta = choices[0].get('delta', {})
                                
                                # Handle content
                                if 'content' in delta and delta['content']:
                                    callback({
                                        "type": "content",
                                        "content": delta['content']
                                    })
                                
                                # Handle tool calls
                                if 'tool_calls' in delta:
                                    callback({
                                        "type": "tool_calls",
                                        "tool_calls": delta['tool_calls']
                                    })
                                    
                        except json.JSONDecodeError:
                            continue
                            
            return True
            
        except Exception as e:
            raise APIError(f"Stream processing error: {str(e)}")

    def _validate_messages(self, messages: List[Dict[str, str]]) -> None:
        """Validate messages format"""
        if not messages:
            raise ValidationError("Messages list cannot be empty")
            
        for message in messages:
            if not isinstance(message, dict):
                raise ValidationError("Each message must be a dictionary")
            
            if "role" not in message or "content" not in message:
                raise ValidationError("Each message must have 'role' and 'content' keys")
            
            if message["role"] not in ["system", "user", "assistant", "tool"]:
                raise ValidationError(f"Invalid message role: {message['role']}")

    def _validate_tools(self, tools: List[Dict[str, Any]]) -> None:
        """Validate tools format"""
        if not tools:
            raise ValidationError("Tools list cannot be empty")
            
        for tool in tools:
            if not isinstance(tool, dict):
                raise ValidationError("Each tool must be a dictionary")
                
            if "type" not in tool or tool["type"] != "function":
                raise ValidationError("Each tool must have type 'function'")
                
            if "function" not in tool:
                raise ValidationError("Each tool must have a 'function' key")
                
            function = tool["function"]
            if not isinstance(function, dict):
                raise ValidationError("Tool function must be a dictionary")
                
            if "name" not in function or "description" not in function:
                raise ValidationError("Function must have 'name' and 'description'")

    def get_models(self) -> List[Dict[str, Any]]:
        """Get available models from Codestral API"""
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }

        try:
            response = requests.get(
                f"{self.config.base_url}/models",
                headers=headers,
                timeout=self.config.timeout,
            )

            if response.status_code != 200:
                raise APIError(
                    f"Models request failed",
                    status_code=response.status_code,
                    response_text=response.text,
                )

            result = response.json()
            return result.get("data", [])

        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Network error getting models: {str(e)}")

    def validate_connection(self) -> bool:
        """Test API connection with a simple chat completion"""
        try:
            # Use a minimal test request
            test_messages = [{"role": "user", "content": "Hi"}]
            
            headers = {
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json",
            }
            
            data = {
                "model": self.config.model,
                "messages": test_messages,
                "max_tokens": 1,  # Minimal response
                "temperature": 0.1,
            }
            
            response = requests.post(
                f"{self.config.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=5,  # Short timeout for quick validation
            )
            
            return response.status_code == 200
            
        except Exception:
            return False