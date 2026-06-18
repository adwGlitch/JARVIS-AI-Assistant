"""
config.py - Configuration Manager for JARVIS AI Assistant
Handles reading and writing user settings (API keys, preferences)
to a local jarvis_config.json file.
"""

import json
import os

# Path to the local config file (stored alongside the scripts)
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "jarvis_config.json")

# Default configuration structure
_DEFAULTS = {
    "gemini_api_key": "",
    "ai_provider": "gemini",        # "gemini" | "openai"
    "ai_model": "gemini-1.5-flash", # Gemini model name
    "tts_enabled": True,
    "ai_response_max_tokens": 512,
}


def load_config() -> dict:
    """
    Load configuration from jarvis_config.json.
    Returns defaults for any missing keys.
    """
    config = dict(_DEFAULTS)  # start with defaults
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
            config.update(saved)
        except (json.JSONDecodeError, IOError) as e:
            print(f"[Config] Could not read config file: {e}. Using defaults.")
    return config


def save_config(config: dict):
    """
    Persist the configuration dictionary to jarvis_config.json.

    Args:
        config (dict): The configuration dict to save.
    """
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)
    except IOError as e:
        print(f"[Config] Could not save config: {e}")


def get(key: str):
    """
    Get a single config value by key.

    Args:
        key (str): The config key.

    Returns:
        The value, or None if the key does not exist.
    """
    return load_config().get(key)


def set_value(key: str, value):
    """
    Set a single config value and save.

    Args:
        key (str): The config key.
        value: The value to store.
    """
    config = load_config()
    config[key] = value
    save_config(config)
