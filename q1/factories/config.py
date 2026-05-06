"""
Configuration management.
Load environment variables once at startup.
"""

import os
import socket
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
API_HOST = os.environ.get("API_HOST", "127.0.0.1")

def _find_available_port(preferred_port: int = 1224) -> int:
    """Find an available port, starting from preferred_port."""
    port = preferred_port
    max_attempts = 10
    for _ in range(max_attempts):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            result = sock.connect_ex((API_HOST, port))
            if result != 0:  # Port is available
                return port
            port += 1
        finally:
            sock.close()
    raise RuntimeError(f"No available ports found between {preferred_port} and {preferred_port + max_attempts}")

API_PORT = int(os.environ.get("API_PORT", _find_available_port(1224)))
API_BASE = f"http://{API_HOST}:{API_PORT}"

# === UI Configuration ===
UI_PORT = 7863

# === GPU Configuration ===
GPU_TIMEOUT_SECONDS = int(os.environ.get("GPU_TIMEOUT_SECONDS", "300"))
MODEL_LOAD_TIMEOUT_SECONDS = int(os.environ.get("MODEL_LOAD_TIMEOUT_SECONDS", "120"))

# === Validation ===
def validate_config():
    """Raise on missing critical configuration."""
    if not SMALLEST_AI_API_KEY or SMALLEST_AI_API_KEY == "YOUR_API_KEY_HERE":
        raise RuntimeError("SMALLEST_AI_API_KEY is not configured")
    if not DEVNAGRI_API_KEY:
        raise RuntimeError("DEVNAGRI_API_KEY is not configured")
