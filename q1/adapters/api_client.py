"""
HTTP client for the Voice Bot API.
Consolidates all API calls in one place for easy reuse and testing.
"""

import json
import tempfile
import os
import logging
from typing import Optional, Dict, Any

import requests

logger = logging.getLogger(__name__)


import asyncio
from typing import Optional, Dict, Any, Tuple

class VoiceBotAPIClient:
    """HTTP client for Voice Bot API."""

    def __init__(self, base_url: str = "http://127.0.0.1:1224"):
        self.base_url = base_url
        self.session = requests.Session()

    async def extract_text(self, text: str) -> str:
        """Send text to LLM and get response."""
        if not text.strip():
            return "Please enter some text."
        try:
            def call():
                return self.session.post(
                    f"{self.base_url}/extract/text",
                    json={"text": text},
                    timeout=120,
                )
            resp = await asyncio.to_thread(call)
            resp.raise_for_status()
            return json.dumps(resp.json(), indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"extract_text failed: {e}")
            return f"Error: {e}"

    async def extract_audio(self, audio_path: str, language: str, sample_rate: int) -> str:
        """Transcribe audio and extract information."""
        if not audio_path:
            return "Please upload an audio file."
        try:
            def call():
                with open(audio_path, "rb") as f:
                    return self.session.post(
                        f"{self.base_url}/extract/audio",
                        files={"file": (os.path.basename(audio_path), f)},
                        params={"language": language, "sample_rate": sample_rate},
                        timeout=120,
                    )
            resp = await asyncio.to_thread(call)
            resp.raise_for_status()
            return json.dumps(resp.json(), indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"extract_audio failed: {e}")
            return f"Error: {e}"

    async def synthesize_speech(
        self,
        text: str,
        language: str,
        speed: float,
        gender: str,
    ) -> Tuple[Optional[str], str]:
        """Generate speech from text."""
        if not text.strip():
            return None, "Please enter some text."
        try:
            def call():
                return self.session.post(
                    f"{self.base_url}/tts/speak",
                    json={
                        "text": text,
                        "language": language,
                        "speed": speed,
                        "gender": gender,
                    },
                    timeout=120,
                )
            resp = await asyncio.to_thread(call)
            resp.raise_for_status()

            ext = "wav" if "wav" in resp.headers.get("Content-Type", "") else "mp3"
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}")
            tmp.write(resp.content)
            tmp.close()
            return tmp.name, "✓ Audio generated successfully"
        except Exception as e:
            logger.error(f"synthesize_speech failed: {e}")
            return None, f"Error: {e}"

    async def voice_pipeline(
        self,
        audio_path: str,
        language: str,
        speed: float,
        gender: str,
        sample_rate: int = 16000,
    ) -> Tuple[Optional[str], str]:
        """Full pipeline: audio → STT → LLM → TTS → audio."""
        if not audio_path:
            return None, "Please upload an audio file."
        try:
            def call():
                with open(audio_path, "rb") as f:
                    return self.session.post(
                        f"{self.base_url}/pipeline/voice",
                        files={"file": (os.path.basename(audio_path), f)},
                        params={
                            "language": language,
                            "speed": speed,
                            "gender": gender,
                            "stt_sample_rate": sample_rate,
                        },
                        timeout=300,
                    )
            resp = await asyncio.to_thread(call)
            resp.raise_for_status()

            ext = "wav" if "wav" in resp.headers.get("Content-Type", "") else "mp3"
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}")
            tmp.write(resp.content)
            tmp.close()
            return tmp.name, "✓ Pipeline complete"
        except Exception as e:
            logger.error(f"voice_pipeline failed: {e}")
            return None, f"Error: {e}"

    async def health_check(self) -> str:
        """Check server health."""
        try:
            def call():
                return self.session.get(f"{self.base_url}/health", timeout=5)
            resp = await asyncio.to_thread(call)
            data = resp.json()
            return f"Status: {data.get('status', 'unknown')}\nModel loaded: {data.get('model_loaded')}\nCUDA: {data.get('cuda')}"
        except Exception as e:
            return f"Server unreachable: {e}"
