"""
Modern async client for Codestral - Non-blocking I/O with streaming support
"""

import asyncio
import aiohttp
import json
import ssl
import certifi
from typing import AsyncGenerator, Dict, Any, Optional, List
from dataclasses import dataclass

from .config import ConfigManager
from .exceptions import APIError, NetworkError, ValidationError


@dataclass
class StreamToken:
    """Represents a streaming token with metadata"""
    content: str
    delta_time: float = 0.0
    token_count: int = 0


class AsyncCodestralClient:
    """Modern async client with streaming support - fixes blocking I/O pain"""

    def __init__(self, config: Optional[ConfigManager] = None):
        self.config = config or ConfigManager()
        self.config.validate()
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        """Async context manager entry"""
        # Check for SSL bypass (for development/troubleshooting)
        import os
        if os.getenv('PYTHONHTTPSVERIFY', '1') == '0':
            # Bypass SSL verification (not recommended for production)
            ssl_context = False
        else:
            # Create SSL context for certificate verification
            ssl_context = ssl.create_default_context(cafile=certifi.where())
        
        # Create connector with SSL context
        connector = aiohttp.TCPConnector(ssl=ssl_context)
        
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=aiohttp.ClientTimeout(total=self.config.timeout),
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json",
            }
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()

    async def chat_completion_stream(
        self,
        messages: List[Dict[str, str]], 
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> AsyncGenerator[StreamToken, None]:
        """
        Stream chat completion tokens in real-time
        
        Args:
            messages: List of message dictionaries
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional API parameters
            
        Yields:
            StreamToken objects with content and metadata
            
        Raises:
            APIError: If API request fails
            NetworkError: If network request fails
            ValidationError: If input validation fails
        """
        if not self.session:
            raise RuntimeError("Client not initialized. Use 'async with' pattern.")
        
        self._validate_messages(messages)
        
        payload = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": max_tokens or self.config.max_tokens,
            "temperature": temperature or self.config.temperature,
            "stream": True,  # Enable streaming
            "top_p": kwargs.get("top_p", 0.95),
        }
        
        # Add any additional parameters
        payload.update({k: v for k, v in kwargs.items() if k not in payload})
        
        try:
            async with self.session.post(
                f"{self.config.base_url}/chat/completions",
                json=payload
            ) as response:
                
                if response.status != 200:
                    error_text = await response.text()
                    raise APIError(
                        f"API request failed",
                        status_code=response.status,
                        response_text=error_text,
                    )
                
                token_count = 0
                start_time = asyncio.get_event_loop().time()
                
                # Parse Server-Sent Events (SSE) manually
                async for line in response.content:
                    line = line.decode('utf-8').strip()
                    
                    if line.startswith('data: '):
                        data = line[6:]  # Remove 'data: ' prefix
                        
                        if data == '[DONE]':
                            break
                        
                        try:
                            parsed = json.loads(data)
                            if 'choices' in parsed and parsed['choices']:
                                delta = parsed['choices'][0].get('delta', {})
                                if 'content' in delta:
                                    token_count += 1
                                    current_time = asyncio.get_event_loop().time()
                                    yield StreamToken(
                                        content=delta['content'],
                                        delta_time=current_time - start_time,
                                        token_count=token_count
                                    )
                        except json.JSONDecodeError:
                            continue  # Skip invalid JSON lines
                            
        except asyncio.TimeoutError:
            raise NetworkError("Request timed out. Please try again.")
        except aiohttp.ClientSSLError as e:
            raise NetworkError(
                f"SSL certificate error: {str(e)}\n"
                "Try: pip install --upgrade certifi\n"
                "Or set environment variable: PYTHONHTTPSVERIFY=0 (not recommended for production)"
            )
        except aiohttp.ClientConnectorError as e:
            raise NetworkError(
                f"Connection error: {str(e)}\n"
                "Check your internet connection and API endpoint"
            )
        except aiohttp.ClientError as e:
            raise NetworkError(f"Network error: {str(e)}")
        except (KeyError, IndexError) as e:
            raise APIError(f"Invalid API response format: {str(e)}")

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs,
    ) -> str:
        """
        Non-streaming chat completion (backward compatibility)
        
        Args:
            messages: List of message dictionaries
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional API parameters
            
        Returns:
            Complete response as string
        """
        full_response = ""
        async for token in self.chat_completion_stream(
            messages, max_tokens, temperature, **kwargs
        ):
            full_response += token.content
        return full_response

    def _validate_messages(self, messages: List[Dict[str, str]]) -> None:
        """Validate message format (same as sync client)"""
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

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        return {
            "model": self.config.model,
            "base_url": self.config.base_url,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "async": True,  # Distinguish from sync client
        }