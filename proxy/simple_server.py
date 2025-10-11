#!/usr/bin/env python3
"""
Simple OpenAI-compatible proxy for Codestral
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import os
import requests
from datetime import datetime
import uuid
from urllib.parse import urlparse

class CodestralHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # Get API key from environment variable
        self.mistral_api_key = os.environ.get('MISTRAL_API_KEY')
        if not self.mistral_api_key:
            # Try to load from config file
            config_path = os.path.expanduser('~/.codestral/config.json')
            if os.path.exists(config_path):
                try:
                    with open(config_path, 'r') as f:
                        config = json.load(f)
                        self.mistral_api_key = config.get('api_key')
                except (json.JSONDecodeError, IOError):
                    pass
        
        if not self.mistral_api_key:
            raise ValueError("Mistral API key not found! Set MISTRAL_API_KEY environment variable or create ~/.codestral/config.json")
            
        self.mistral_base_url = "https://codestral.mistral.ai/v1"
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == "/v1/models":
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {
                "object": "list",
                "data": [
                    {
                        "id": "codestral-latest",
                        "object": "model",
                        "created": int(datetime.now().timestamp()),
                        "owned_by": "mistral-ai"
                    }
                ]
            }
            
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        """Handle POST requests"""
        # Safely get Content-Length (may be missing)
        content_length_header = self.headers.get('Content-Length')
        try:
            content_length = int(content_length_header) if content_length_header is not None else 0
        except ValueError:
            content_length = 0

        post_data = b""
        if content_length > 0:
            post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8')) if post_data else {}
            
            if self.path == "/v1/chat/completions":
                self.handle_chat_completions(data)
            elif self.path == "/v1/completions":
                self.handle_completions(data)
            else:
                self.send_response(404)
                self.end_headers()
        except Exception as e:
            self.send_error_response(str(e))
    
    def do_OPTIONS(self):
        """Handle preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()
    
    def handle_chat_completions(self, data):
        """Handle chat completions requests"""
        try:
            # Convert to Codestral format
            codestral_request = {
                "model": "codestral-latest",
                "messages": data.get("messages", []),
                "temperature": data.get("temperature", 0.1),
                "max_tokens": data.get("max_tokens", 1000),
                "top_p": data.get("top_p", 0.95),
                "stream": False
            }
            
            # Make request to Codestral
            headers = {
                "Authorization": f"Bearer {self.mistral_api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                f"{self.mistral_base_url}/chat/completions",
                json=codestral_request,
                headers=headers,
                timeout=30
            )
            
            if not (200 <= response.status_code < 300):
                self.send_error_response(f"Codestral API error: {response.status_code} {response.text}")
                return
            
            result = response.json()
            
            # Convert to OpenAI format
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
                            "content": result["choices"][0]["message"]["content"]
                        },
                        "finish_reason": result["choices"][0].get("finish_reason", "stop")
                    }
                ],
                "usage": result.get("usage", {
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "total_tokens": 0
                })
            }
            
            self.send_json_response(openai_response)
            
        except Exception as e:
            self.send_error_response(str(e))
    
    def handle_completions(self, data):
        """Handle text completions requests"""
        try:
            # Convert to chat format
            messages = [{"role": "user", "content": data.get("prompt", "")}]
            
            chat_data = {
                "messages": messages,
                "temperature": data.get("temperature", 0.1),
                "max_tokens": data.get("max_tokens", 1000),
                "top_p": data.get("top_p", 0.95)
            }
            
            self.handle_chat_completions(chat_data)
            
        except Exception as e:
            self.send_error_response(str(e))
    
    def send_json_response(self, data):
        """Send JSON response"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
    
    def send_error_response(self, message):
        """Send error response"""
        self.send_response(500)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        error_response = {
            "error": {
                "message": message,
                "type": "internal_error",
                "code": 500
            }
        }
        
        self.wfile.write(json.dumps(error_response).encode())
    
    def log_message(self, format, *args):
        """Override to customize logging"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")

def main():
    server_address = ('localhost', 8080)
    httpd = HTTPServer(server_address, CodestralHandler)
    
    print("🚀 Codestral Proxy Server running on http://localhost:8080")
    print("📡 OpenAI-compatible endpoints:")
    print("   • POST /v1/chat/completions")
    print("   • POST /v1/completions")
    print("   • GET  /v1/models")
    # Do not print full API key to avoid accidental leakage; show masked state
    key_present = bool(os.environ.get('MISTRAL_API_KEY'))
    print(f"🔑 Using Mistral API Key: {'set' if key_present else 'not set'}")
    print("⚡ Ready to serve GitHub Copilot CLI!")
    print("Press Ctrl+C to stop the server")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Shutting down Codestral proxy server...")
        httpd.server_close()

if __name__ == "__main__":
    main()
