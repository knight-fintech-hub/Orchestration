

import asyncio
import json
import os
import logging
import websockets

logger = logging.getLogger(__name__)

PULSE_WS_URL = "wss://api.smallest.ai/waves/v1/pulse/get_text"
CHUNK_SIZE = 4096
STT_TIMEOUT = 60


async def transcribe_audio(
    audio_path: str,
    api_key: str,
    language: str = "en",
    sample_rate: int = 16000,
    encoding: str = "linear16",
) -> str:
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    params = (
        f"?language={language}"
        f"&encoding={encoding}"
        f"&sample_rate={sample_rate}"
        f"&full_transcript=true"
        f"&word_timestamps=false"
    )
    url = PULSE_WS_URL + params
    headers = {"Authorization": f"Bearer {api_key}"}
    transcript_parts = []
    transcript_parts_partial = []

    logger.info(f"Connecting to Pulse STT: {url}")

    async with websockets.connect(url, additional_headers=headers) as ws:
        logger.info("WebSocket connected.")

        async def send_audio():
            logger.info("Sending audio chunks...")
            with open(audio_path, "rb") as f:
                while True:
                    chunk = f.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    await ws.send(chunk)
            logger.info("All chunks sent, sending CloseStream...")
            await ws.send(json.dumps({"type": "CloseStream"}))
            logger.info("CloseStream sent.")

        async def receive_transcripts():
            try:
                async for raw_msg in ws:
                    # logger.info(f"[STT raw] {str(raw_msg)[:200]}")
                    try:
                        msg = json.loads(raw_msg)
                    except Exception:
                        continue
                    transcript = msg.get("transcript") or msg.get("text") or ""
                    is_final = msg.get("is_final", False)
                    is_last = msg.get("is_last", False)
                    if transcript:
                        logger.info(f"[STT] final={is_final} last={is_last} -> {transcript[:80]}")
                    if is_final and transcript:
                        transcript_parts.append(transcript)
                    elif transcript:
                        # keep latest partial as fallback
                        transcript_parts_partial.append(transcript)
                    if is_last:
                        logger.info("Got is_last, done.")
                        break
            except websockets.exceptions.ConnectionClosed as e:
                logger.warning(f"WebSocket closed: {e}")

        sender = asyncio.create_task(send_audio())
        receiver = asyncio.create_task(receive_transcripts())

        try:
            # Wait for sender to finish first
            await sender
            # Then wait for receiver with a shorter timeout (e.g. 5 seconds) for the final transcript
            await asyncio.wait_for(receiver, timeout=5.0)
        except asyncio.TimeoutError:
            logger.warning("STT receiver timed out after sending audio, using partial transcript.")
            receiver.cancel()
        except Exception as e:
            logger.error(f"STT processing error: {e}")
            sender.cancel()
            receiver.cancel()

    result = " ".join(transcript_parts).strip()
    if not result:
        # fall back to last partial transcript if no finals received
        result = transcript_parts_partial[-1].strip() if transcript_parts_partial else ""
    logger.info(f"STT done. Result: '{result[:100]}'")
    return result


def transcribe_audio_sync(audio_path, api_key, language="en", sample_rate=16000, encoding="linear16"):
    return asyncio.run(transcribe_audio(audio_path, api_key, language, sample_rate, encoding))
