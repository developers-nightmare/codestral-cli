"""
Configuration management for Codestral CLI
"""

import os
import json
from pathlib import Path
from typing import Optional, Dict, Any

from .exceptions import ConfigError


class ConfigManager:
    """Manages configuration for Codestral CLI"""

    DEFAULT_CONFIG_PATH = Path.home() / ".codestral" / "config.json"
    DEFAULT_MODEL = "codestral-latest"
    DEFAULT_BASE_URL = "https://codestral.mistral.ai/v1"
    DEFAULT_TIMEOUT = 60
    DEFAULT_MAX_TOKENS = 2000
    DEFAULT_TEMPERATURE = 0.1

    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or self.DEFAULT_CONFIG_PATH
        self._config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file and environment"""
        config = {
            "api_key": None,
            "model": self.DEFAULT_MODEL,
            "base_url": self.DEFAULT_BASE_URL,
            "timeout": self.DEFAULT_TIMEOUT,
            "max_tokens": self.DEFAULT_MAX_TOKENS,
            "temperature": self.DEFAULT_TEMPERATURE,
            "show_loader": True,
            "conversation_history_limit": 10,
            "enable_autonomous_tools": False,
        }

        # Load from config file
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    file_config = json.load(f)
                    config.update(file_config)
            except (json.JSONDecodeError, IOError) as e:
                raise ConfigError(f"Error loading config file {self.config_path}: {e}")

        # Override with environment variables
        env_api_key = os.environ.get("MISTRAL_API_KEY")
        if env_api_key:
            config["api_key"] = env_api_key

        # Override with additional env vars if needed
        if os.environ.get("MISTRAL_MODEL"):
            config["model"] = os.environ.get("MISTRAL_MODEL")

        if os.environ.get("MISTRAL_BASE_URL"):
            config["base_url"] = os.environ.get("MISTRAL_BASE_URL")

        if os.environ.get("CODESTRAL_ENABLE_AUTONOMOUS_TOOLS"):
            config["enable_autonomous_tools"] = os.environ.get("CODESTRAL_ENABLE_AUTONOMOUS_TOOLS").lower() in ["true", "1", "yes"]

        return config

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set configuration value"""
        self._config[key] = value

    def save_config(self) -> None:
        """Save current configuration to file"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                # Don't save sensitive data like API key to file
                save_config = {k: v for k, v in self._config.items() if k != "api_key"}
                json.dump(save_config, f, indent=2)
        except IOError as e:
            raise ConfigError(f"Error saving config file {self.config_path}: {e}")

    def validate(self) -> None:
        """Validate configuration"""
        if not self._config.get("api_key"):
            raise ConfigError(
                "API key not found. Set it using:\n"
                "1. Environment variable: export MISTRAL_API_KEY='your-key'\n"
                "2. Config file: ~/.codestral/config.json\n"
                "3. Pass directly to CodestralClient(api_key='your-key')"
            )

    @property
    def api_key(self) -> Optional[str]:
        return self._config.get("api_key")

    @property
    def model(self) -> str:
        return self._config.get("model", self.DEFAULT_MODEL)

    @property
    def base_url(self) -> str:
        return self._config.get("base_url", self.DEFAULT_BASE_URL)

    @property
    def timeout(self) -> int:
        return self._config.get("timeout", self.DEFAULT_TIMEOUT)

    @property
    def max_tokens(self) -> int:
        return self._config.get("max_tokens", self.DEFAULT_MAX_TOKENS)

    @property
    def temperature(self) -> float:
        return self._config.get("temperature", self.DEFAULT_TEMPERATURE)

    @property
    def show_loader(self) -> bool:
        return self._config.get("show_loader", True)

    @property
    def conversation_history_limit(self) -> int:
        return self._config.get("conversation_history_limit", 10)

    @property
    def enable_autonomous_tools(self) -> bool:
        return self._config.get("enable_autonomous_tools", False)