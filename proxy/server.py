#!/usr/bin/env python3
"""
OpenAI-compatible proxy server for Codestral
This allows GitHub Copilot CLI to use Codestral as an AI provider
"""

import json
import asyncio
import aiohttp
from aiohttp import web
import os
from datetime import datetime
import uuid


class CodestralProxy:
    def __init__(self):
        # Get API key from environment variable
        self.mistral_api_key = os.environ.get("MISTRAL_API_KEY")
        if not self.mistral_api_key:
            # Try to load from config file
            config_path = os.path.expanduser("~/.codestral/config.json")
            if os.path.exists(config_path):
                try:
                    import json

                    with open(config_path, "r") as f:
                        config = json.load(f)
                        self.mistral_api_key = config.get("api_key")
                except (json.JSONDecodeError, IOError):
                    pass

        if not self.mistral_api_key:
            raise ValueError(
                "Mistral API key not found! Set MISTRAL_API_KEY environment variable or create ~/.codestral/config.json"
            )

        self.mistral_base_url = "https://codestral.mistral.ai/v1"

    async def handle_chat_completions(self, request):
        """Handle OpenAI chat completions format and convert to Codestral"""
        try:
            # Parse request
            data = await request.json()

            # Convert OpenAI format to Codestral format
            codestral_request = {
                "model": "codestral-latest",
                "messages": data.get("messages", []),
                "temperature": data.get("temperature", 0.1),
                "max_tokens": data.get("max_tokens", 1000),
                "top_p": data.get("top_p", 0.95),
                "stream": data.get("stream", False),
            }

            # Make request to Codestral
            headers = {
                "Authorization": f"Bearer {self.mistral_api_key}",
                "Content-Type": "application/json",
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.mistral_base_url}/chat/completions",
                    json=codestral_request,
                    headers=headers,
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        return web.json_response(
                            {
                                "error": {
                                    "message": f"Codestral API error: {error_text}",
                                    "type": "api_error",
                                    "code": response.status,
                                }
                            },
                            status=response.status,
                        )

                    result = await response.json()

                    # Convert Codestral response to OpenAI format
                    openai_response = {
                        "id": f"chatcmpl-{uuid.uuid4().hex}",
                        "object": "chat.completion",
                        "created": int(datetime.now().timestamp()),
                        "model": "codestral-latest",
                        "choices": [
                            {
                                "index": 0,
                                "message": {
                                    "role": "assistant",
                                    "content": result["choices"][0]["message"][
                                        "content"
                                    ],
                                },
                                "finish_reason": result["choices"][0].get(
                                    "finish_reason", "stop"
                                ),
                            }
                        ],
                        "usage": result.get(
                            "usage",
                            {
                                "prompt_tokens": 0,
                                "completion_tokens": 0,
                                "total_tokens": 0,
                            },
                        ),
                    }

                    return web.json_response(openai_response)

        except Exception as e:
            return web.json_response(
                {"error": {"message": str(e), "type": "internal_error", "code": 500}},
                status=500,
            )

    async def handle_models(self, request):
        """Handle models list request"""
        return web.json_response(
            {
                "object": "list",
                "data": [
                    {
                        "id": "codestral-latest",
                        "object": "model",
                        "created": int(datetime.now().timestamp()),
                        "owned_by": "mistral-ai",
                    }
                ],
            }
        )

    async def handle_completions(self, request):
        """Handle text completions (legacy format)"""
        try:
            data = await request.json()

            # Convert to chat format
            messages = [{"role": "user", "content": data.get("prompt", "")}]

            # Create chat completion request
            chat_request = {
                "messages": messages,
                "temperature": data.get("temperature", 0.1),
                "max_tokens": data.get("max_tokens", 1000),
                "top_p": data.get("top_p", 0.95),
            }

            # Use chat completions endpoint
            fake_request = type(
                "obj",
                (object,),
                {
                    "json": lambda: asyncio.create_task(
                        asyncio.coroutine(lambda: chat_request)()
                    )
                },
            )()

            chat_response = await self.handle_chat_completions(fake_request)

            if chat_response.status != 200:
                return chat_response

            chat_data = json.loads(chat_response.text)

            # Convert back to completions format
            completions_response = {
                "id": chat_data["id"],
                "object": "text_completion",
                "created": chat_data["created"],
                "model": chat_data["model"],
                "choices": [
                    {
                        "text": chat_data["choices"][0]["message"]["content"],
                        "index": 0,
                        "finish_reason": chat_data["choices"][0]["finish_reason"],
                    }
                ],
                "usage": chat_data["usage"],
            }

            return web.json_response(completions_response)

        except Exception as e:
            return web.json_response(
                {"error": {"message": str(e), "type": "internal_error", "code": 500}},
                status=500,
            )


async def create_app():
    """Create the aiohttp application"""
    proxy = CodestralProxy()

    app = web.Application()

    # Add routes
    app.router.add_post("/v1/chat/completions", proxy.handle_chat_completions)
    app.router.add_post("/v1/completions", proxy.handle_completions)
    app.router.add_get("/v1/models", proxy.handle_models)

    # Add CORS headers
    async def add_cors_header(request, handler):
        response = await handler(request)
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        return response

    app.middlewares.append(add_cors_header)

    return app


async def main():
    """Main function to run the server"""
    app = await create_app()

    # Run server
    runner = web.AppRunner(app)
    await runner.setup()

    site = web.TCPSite(runner, "localhost", 8080)
    await site.start()

    print("🚀 Codestral Proxy Server running on http://localhost:8080")
    print("📡 OpenAI-compatible endpoints:")
    print("   • POST /v1/chat/completions")
    print("   • POST /v1/completions")
    print("   • GET  /v1/models")
    print("🔑 Using Mistral API Key: 5BQ...NSZ")
    print("⚡ Ready to serve GitHub Copilot CLI!")

    try:
        await asyncio.Future()  # Run forever
    except KeyboardInterrupt:
        print("\n👋 Shutting down Codestral proxy server...")
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
