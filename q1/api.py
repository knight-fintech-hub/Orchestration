import os
import re
import json
import tempfile
import logging
import requests
from pathlib import Path

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env")

import torch
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

from q1.stt_client import transcribe_audio
from q1.gpu_manager import gpu_manager
from q1.ttt_orchestrator import TTTOrchestrator
from fastapi.responses import StreamingResponse
from typing import Optional, List
import q1.db as db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_PATH = os.environ.get("QWEN_MODEL_PATH", "/path/to/Qwen2.5-7B-Instruct")
SMALLEST_AI_API_KEY = os.environ.get("SMALLEST_AI_API_KEY", "YOUR_API_KEY_HERE")
DEVNAGRI_API_KEY = os.environ.get("DEVNAGRI_API_KEY", "")

DEVNAGRI_TTS_URL = "https://audio.devnagri.com/demo/text_to_speech"

app = FastAPI(
    title="voice bot",
    description="",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

TEXT_MODEL_KEY = "qwen-text-to-text"
TEXT_MODEL_MEMORY_GB = 10.0

# TTT Orchestrator
ttt = TTTOrchestrator(model_path=MODEL_PATH)

@app.on_event("startup")
async def startup():
    await ttt.start()

@app.on_event("shutdown")
async def shutdown():
    await ttt.stop()


class TextRequest(BaseModel):
    text: str = Field(..., description="Any text or question.", example="hi")
    chat_id: Optional[str] = Field(None, description="Session ID")


@app.post("/extract/text", tags=["Extraction"], summary="Chat with LLM")
async def extract_from_text(body: TextRequest):
    if not body.text.strip():
        raise HTTPException(status_code=400, detail="text must not be empty.")
    try:
        result = await ttt.chat(user_text=body.text, chat_id=body.chat_id)
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"/extract/text error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/extract/audio", tags=["Extraction"], summary="Extract from audio")
async def extract_from_audio(
    file: UploadFile = File(..., description="Audio file (WAV/PCM, 16kHz recommended)."),
    language: str = "en",
    sample_rate: int = 16000,
    chat_id: str | None = None,
):
    """Upload audio → Smallest AI STT transcribes it → TTT Orchestrator (CoT) processes it."""
    if not SMALLEST_AI_API_KEY or SMALLEST_AI_API_KEY == "YOUR_API_KEY_HERE":
        raise HTTPException(status_code=500, detail="SMALLEST_AI_API_KEY is not configured.")

    suffix = os.path.splitext(file.filename)[-1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        transcript = await transcribe_audio(
            audio_path=tmp_path, api_key=SMALLEST_AI_API_KEY,
            language=language, sample_rate=sample_rate,
        )
    except Exception as e:
        logger.error(f"STT error: {e}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"STT failed: {e}")
    finally:
        os.unlink(tmp_path)

    if not transcript.strip():
        raise HTTPException(status_code=422, detail="STT returned empty transcript.")

    try:
        result = await ttt.chat(user_text=transcript, chat_id=chat_id)
        result["transcript"] = transcript
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"/extract/audio LLM error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health", tags=["Health"], summary="Health check")
def health():
    mem = gpu_manager.get_gpu_memory_info()
    return {
        "status": "ok",
        "model_loaded": gpu_manager.current_model_key == "qwen-text-to-text",
        "cuda": torch.cuda.is_available(),
        "gpu_memory": mem,
    }


class TTSRequest(BaseModel):
    text: str = Field(..., description="Text to send to Qwen LLM. The LLM response will be converted to audio.")
    language: str = Field("en", description="Language code (en, hi, pa, gu, ta, ka, bn, mr, te, ml, as, or, ru, fr, ar-AE, ar-SA)")
    speed: float = Field(1.0, description="Speech speed, range 0.3 to 4.", ge=0.3, le=4.0)
    gender: str = Field("FEMALE", description="Voice gender: MALE or FEMALE")
    chat_id: Optional[str] = Field(None, description="Session ID")


@app.post(
    "/tts/speak",
    tags=["Text to Speech"],
    summary="LLM response as audio",
    description=(
        "Send any text/question → TTT Orchestrator generates a response → "
        "Devnagri TTS converts that response to audio → returns audio file."
    ),
    response_class=Response,
)
async def tts_speak(body: TTSRequest):
    """Text → TTT Orchestrator → Devnagri TTS → audio (mp3/wav)"""
    if not DEVNAGRI_API_KEY:
        raise HTTPException(status_code=500, detail="DEVNAGRI_API_KEY is not configured.")
    try:
        llm_result = await ttt.chat(user_text=body.text, chat_id=body.chat_id)
        llm_text = llm_result.get("final_answer", "")
    except Exception as e:
        logger.error(f"LLM error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"LLM failed: {e}")

    logger.info(f"LLM response for TTS: {llm_text[:100]}")

    # Step 2: Send LLM text to Devnagri TTS
    try:
        tts_resp = requests.post(
            DEVNAGRI_TTS_URL,
            headers={
                "accept": "application/json",
                "access_token": DEVNAGRI_API_KEY,
                "Content-Type": "application/json",
            },
            json={
                "text": llm_text,
                "language": body.language,
                "speed": body.speed,
                "gender": body.gender,
            },
            timeout=30,
        )
        tts_resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        logger.error(f"Devnagri TTS error: {e}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"TTS API failed: {e}")

    content_type = tts_resp.headers.get("Content-Type", "audio/mpeg")
    ext = "wav" if "wav" in content_type else "mp3"
    
    return Response(
        content=tts_resp.content,
        media_type=content_type,
        headers={
            "Content-Disposition": f"attachment; filename=response.{ext}",
            "X-Chat-ID": llm_result.get("chat_id", ""),
            "X-LLM-Response": llm_text.encode('utf-8').decode('latin-1') # Pass headers for UI
        },
    )


# ---------------------------------------------------------------------------
# Combined Pipeline: Audio → STT → LLM → TTS → Audio
# ---------------------------------------------------------------------------

@app.post(
    "/pipeline/voice",
    tags=["Pipeline"],
    summary="Full voice pipeline",
    description=(
        "Upload audio → **Smallest AI STT** transcribes it → "
        "**TTT Orchestrator** generates a reasoning-based response → "
        "**Devnagri TTS** speaks the response → returns audio file."
    ),
    response_class=Response,
)
async def voice_pipeline(
    file: UploadFile = File(..., description="Input audio file (WAV/PCM, 16kHz recommended)."),
    language: str = "en",
    speed: float = 1.0,
    gender: str = "FEMALE",
    stt_sample_rate: int = 16000,
    chat_id: str | None = None,
):
    if not SMALLEST_AI_API_KEY or SMALLEST_AI_API_KEY == "YOUR_API_KEY_HERE":
        raise HTTPException(status_code=500, detail="SMALLEST_AI_API_KEY is not configured.")
    if not DEVNAGRI_API_KEY:
        raise HTTPException(status_code=500, detail="DEVNAGRI_API_KEY is not configured.")

    # --- Step 1: Save uploaded audio ---
    suffix = os.path.splitext(file.filename)[-1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    # --- Step 2: STT via Smallest AI ---
    try:
        logger.info("[Pipeline] Step 1: STT transcription...")
        transcript = await transcribe_audio(
            audio_path=tmp_path,
            api_key=SMALLEST_AI_API_KEY,
            language=language,
            sample_rate=stt_sample_rate,
        )
        logger.info(f"[Pipeline] Transcript: {transcript[:100]}")
    except Exception as e:
        logger.error(f"[Pipeline] STT failed: {e}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"STT failed: {e}")
    finally:
        os.unlink(tmp_path)

    if not transcript.strip():
        raise HTTPException(status_code=422, detail="STT returned empty transcript.")

    # --- Step 3: LLM response ---
    try:
        logger.info("[Pipeline] Step 2: LLM inference (Orchestrator)...")
        llm_result = await ttt.chat(user_text=transcript, chat_id=chat_id)
        llm_text = llm_result.get("final_answer", "")
        logger.info(f"[Pipeline] LLM response: {llm_text[:100]}")
    except Exception as e:
        logger.error(f"[Pipeline] LLM failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"LLM failed: {e}")

    # --- Step 4: TTS via Devnagri ---
    try:
        logger.info("[Pipeline] Step 3: TTS synthesis...")
        tts_resp = requests.post(
            DEVNAGRI_TTS_URL,
            headers={
                "accept": "application/json",
                "access_token": DEVNAGRI_API_KEY,
                "Content-Type": "application/json",
            },
            json={"text": llm_text, "language": language, "speed": speed, "gender": gender},
            timeout=30,
        )
        tts_resp.raise_for_status()
        logger.info("[Pipeline] TTS done.")
    except requests.exceptions.RequestException as e:
        logger.error(f"[Pipeline] TTS failed: {e}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"TTS failed: {e}")

    content_type = tts_resp.headers.get("Content-Type", "audio/mpeg")
    ext = "wav" if "wav" in content_type else "mp3"
    
    return Response(
        content=tts_resp.content,
        media_type=content_type,
        headers={
            "Content-Disposition": f"attachment; filename=pipeline_response.{ext}",
            "X-Chat-ID": llm_result.get("chat_id", ""),
            "X-Transcript": transcript.encode('utf-8').decode('latin-1'),
            "X-LLM-Response": llm_text.encode('utf-8').decode('latin-1')
        },
    )


# ---------------------------------------------------------------------------
# TTT Orchestration endpoints
# ---------------------------------------------------------------------------

class TTTChatRequest(BaseModel):
    message: str = Field(..., description="User message")
    chat_id: Optional[str] = Field(default=None, description="Session ID (omit to start new)")
    max_new_tokens: Optional[int] = Field(default=512)
    temperature: Optional[float] = Field(default=0.7)
    top_p: Optional[float] = Field(default=0.9)


@app.post("/ttt/chat", tags=["Text-to-Text Orchestration"], summary="Chat with session + CoT routing")
async def ttt_chat(body: TTTChatRequest):
    """Non-streaming chat. Maintains session history, routes prompt, strips CoT tags."""
    try:
        result = await ttt.chat(
            user_text=body.message,
            chat_id=body.chat_id,
            max_new_tokens=body.max_new_tokens,
            temperature=body.temperature,
            top_p=body.top_p,
        )
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"/ttt/chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ttt/chat/stream", tags=["Text-to-Text Orchestration"], summary="Streaming chat (SSE)")
async def ttt_chat_stream(body: TTTChatRequest):
    """Streaming chat — returns tokens as Server-Sent Events."""
    async def event_generator():
        try:
            async for token in ttt.chat_stream(
                user_text=body.message,
                chat_id=body.chat_id,
                max_new_tokens=body.max_new_tokens,
                temperature=body.temperature,
                top_p=body.top_p,
            ):
                yield f"data: {token}\n\n"
        except Exception as e:
            yield f"data: [ERROR] {str(e)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/ttt/sessions", tags=["Text-to-Text Orchestration"], summary="List all chat sessions")
async def ttt_list_sessions():
    return ttt.list_sessions()


@app.get("/ttt/sessions/{chat_id}", tags=["Text-to-Text Orchestration"], summary="Get session history")
async def ttt_get_session(chat_id: str):
    history = ttt.get_session_history(chat_id)
    if history is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return history


@app.delete("/ttt/sessions/{chat_id}", tags=["Text-to-Text Orchestration"], summary="Delete session")
async def ttt_delete_session(chat_id: str):
    if ttt.delete_session(chat_id):
        return {"message": "Session deleted"}
    raise HTTPException(status_code=404, detail="Session not found")
