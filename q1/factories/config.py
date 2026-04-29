"""
Configuration management.
Load environment variables once at startup.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

# === Model Paths ===
QWEN_MODEL_PATH = os.environ.get("QWEN_MODEL_PATH", "/path/to/Qwen2.5-7B-Instruct")

# === API Keys ===
SMALLEST_AI_API_KEY = os.environ.get("SMALLEST_AI_API_KEY", "YOUR_API_KEY_HERE")
DEVNAGRI_API_KEY = os.environ.get("DEVNAGRI_API_KEY", "")

# === External Service URLs ===
DEVNAGRI_TTS_URL = "https://audio.devnagri.com/demo/text_to_speech"

# === Model Configuration ===
TEXT_MODEL_KEY = "qwen-text-to-text"
TEXT_MODEL_MEMORY_GB = 10.0

# === API Configuration ===
API_BASE = "http://127.0.0.1:1224"
API_HOST = "127.0.0.1"
API_PORT = 1224

# === UI Configuration ===
UI_PORT = 7863

# === Validation ===
def validate_config():
    """Raise on missing critical configuration."""
    if not SMALLEST_AI_API_KEY or SMALLEST_AI_API_KEY == "YOUR_API_KEY_HERE":
        raise RuntimeError("SMALLEST_AI_API_KEY is not configured")
    if not DEVNAGRI_API_KEY:
        raise RuntimeError("DEVNAGRI_API_KEY is not configured")
