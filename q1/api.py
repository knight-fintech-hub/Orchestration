import os
import sys
from pathlib import Path

# Add project root to sys.path to allow running this script directly
root_dir = str(Path(__file__).resolve().parent.parent)
if root_dir not in sys.path:
    sys.path.append(root_dir)

import logging
import tempfile
from typing import Optional
import torch
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
from q1.factories.di_container import container
from q1.dtos.text_dto import TextExtractionRequest, TextExtractionResponse, TextToSpeechRequest
from q1.dtos.audio_dto import AudioExtractionRequest, VoicePipelineRequest
from q1.factories.gpu_manager import gpu_manager
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
# Get services from DI container
ttt = container.get_orchestrator()
text_service = container.get_text_service()
audio_service = container.get_audio_service()
speech_service = container.get_speech_service()
pipeline_service = container.get_pipeline_service()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await ttt.start()
    yield
    # Shutdown
    await ttt.stop()

app = FastAPI(
    title="voice bot",
    description="Multi-modal voice AI assistant with design patterns",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class TextRequest(BaseModel):
    text: str = Field(..., description="Any text or question.", json_schema_extra={"example": "hi"})
    chat_id: Optional[str] = Field(None, description="Session ID")


ACTIVE_REQUESTS = 0
REQUEST_COUNT = 0

# --- Auth Models ---
class SignupRequest(BaseModel):
    username: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

@app.post("/auth/signup", tags=["Auth"], summary="Register a new user")
async def signup(body: SignupRequest):
    import uuid
    import q1.repositories.db as db
    
    # Very basic validation
    if len(body.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
        
    user_id = str(uuid.uuid4())
    success = db.create_user(user_id=user_id, username=body.username, useremail=body.email)
    if not success:
        raise HTTPException(status_code=400, detail="User with this email already exists")
        
    return {
        "success": True, 
        "user": {"id": user_id, "username": body.username, "email": body.email},
        "token": "mock-token-" + user_id  # Real implementation should use JWT
    }

@app.post("/auth/login", tags=["Auth"], summary="Login existing user")
async def login(body: LoginRequest):
    import q1.repositories.db as db
    
    user = db.get_user_by_email(body.email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
        
    # In a real app we would verify password hash here
    
    return {
        "success": True,
        "user": {"id": user["id"], "username": user["username"], "email": user["useremail"]},
        "token": "mock-token-" + user["id"]
    }

@app.post("/extract/text", tags=["Extraction"], summary="Chat with LLM")
async def extract_from_text(body: TextExtractionRequest):
    """Send text to LLM and get structured response."""
    global ACTIVE_REQUESTS
    ACTIVE_REQUESTS += 1
    logger.info(f"╔════ SEARCH START ════╗")
    logger.info(f"║ [CONCURRENCY] Active Users: {ACTIVE_REQUESTS}")
    logger.info(f"║ [START] Text: {body.text[:40]}...")
    logger.info(f"╚══════════════════════╝")

    if not body.text.strip():
        ACTIVE_REQUESTS -= 1
        raise HTTPException(status_code=400, detail="text must not be empty.")
    try:
        response = await text_service.extract_text(body)
        logger.info(f"✅ [FINISH] Active Users remaining: {ACTIVE_REQUESTS - 1}")
        return JSONResponse(content=response.to_dict())
    except Exception as e:
        logger.error(f"/extract/text error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        ACTIVE_REQUESTS -= 1


@app.post("/extract/audio", tags=["Extraction"], summary="Extract from audio")
async def extract_from_audio(
    file: UploadFile = File(..., description="Audio file (WAV/PCM, 16kHz recommended)."),
    language: str = "en",
    sample_rate: int = 16000,
    chat_id: str | None = None,
):
    """Upload audio → STT transcribes it → LLM processes it."""
    suffix = os.path.splitext(file.filename)[-1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        request = AudioExtractionRequest(
            audio_path=tmp_path,
            language=language,
            sample_rate=sample_rate,
            chat_id=chat_id,
        )
        response = await audio_service.extract_audio(request)
        return JSONResponse(content=response.to_dict())
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"/extract/audio error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        os.unlink(tmp_path)


@app.get("/health", tags=["Health"], summary="Health check")
def health():
    mem = gpu_manager.get_gpu_memory_info()
    return {
        "status": "ok",
        "model_loaded": gpu_manager.current_model_key == "qwen-text-to-text",
        "cuda": torch.cuda.is_available(),
        "gpu_memory": mem,
    }


@app.post(
    "/tts/speak",
    tags=["Text to Speech"],
    summary="LLM response as audio",
    description=(
        "Send any text/question → LLM generates a response → "
        "Devnagri TTS converts that response to audio → returns audio file."
    ),
    response_class=Response,
)
async def tts_speak(body: TextToSpeechRequest):
    """Text → LLM → TTS → audio (mp3/wav)"""
    if not body.text.strip():
        raise HTTPException(status_code=400, detail="text must not be empty.")

    try:
        response = await speech_service.synthesize_speech(body)
        ext = "wav" if "wav" in response.content_type else "mp3"
        return Response(
            content=response.audio_bytes,
            media_type=response.content_type,
            headers={
                "Content-Disposition": f"attachment; filename=response.{ext}",
                "X-Chat-ID": response.chat_id,
                "X-LLM-Response": response.llm_response.encode('utf-8').decode('latin-1')
            },
        )
    except Exception as e:
        logger.error(f"/tts/speak error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post(
    "/pipeline/voice",
    tags=["Pipeline"],
    summary="Full voice pipeline",
    description=(
        "Upload audio → STT transcribes it → LLM generates response → "
        "TTS speaks the response → returns audio file."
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
    """Audio → STT → LLM → TTS → Audio"""
    suffix = os.path.splitext(file.filename)[-1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        request = VoicePipelineRequest(
            audio_path=tmp_path,
            language=language,
            speed=speed,
            gender=gender,
            sample_rate=stt_sample_rate,
            chat_id=chat_id,
        )
        response = await pipeline_service.process_voice_pipeline(request)

        ext = "wav" if "wav" in response.content_type else "mp3"
        return Response(
            content=response.audio_bytes,
            media_type=response.content_type,
            headers={
                "Content-Disposition": f"attachment; filename=pipeline_response.{ext}",
                "X-Chat-ID": response.chat_id,
                "X-Transcript": response.transcript.encode('utf-8').decode('latin-1'),
                "X-LLM-Response": response.llm_response.encode('utf-8').decode('latin-1')
            },
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"/pipeline/voice error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        os.unlink(tmp_path)


# ---------------------------------------------------------------------------
# TTT Orchestration endpoints
# ---------------------------------------------------------------------------

class TTTChatRequest(BaseModel):
    message: str = Field(..., description="User message")
    chat_id: Optional[str] = Field(default=None, description="Session ID (omit to start new)")
    username: str = Field(default="anonymous", description="Username for the session")
    user_id: Optional[str] = Field(default=None, description="User ID from auth")
    max_new_tokens: Optional[int] = Field(default=512)
    temperature: Optional[float] = Field(default=0.7)
    top_p: Optional[float] = Field(default=0.9)


@app.post("/ttt/chat", tags=["Text-to-Text Orchestration"], summary="Chat with session + CoT routing")
async def ttt_chat(body: TTTChatRequest):
    """
    Non-streaming chat.
    Maintains session history, routes prompt intelligently, strips CoT tags.

    The LLM receives a comprehensive prompt that guides behavior based on input context.
    """
    global REQUEST_COUNT
    REQUEST_COUNT += 1
    current_count = REQUEST_COUNT
    logger.info(f"\n[Request {current_count} START]")
    logger.info(f"╔════ TTT CHAT START ════╗")
    logger.info(f"║ USER: {body.message[:100]}")
    logger.info(f"╚════════════════════════╝\n")
    try:
        result = await ttt.chat(
            user_text=body.message,
            chat_id=body.chat_id,
            username=body.username,
            user_id=body.user_id,
            max_new_tokens=body.max_new_tokens,
            temperature=body.temperature,
            top_p=body.top_p,
        )
        logger.info(f"[Request {current_count} FINISH]")
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"/ttt/chat error (Req {current_count}): {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ttt/chat/stream", tags=["Text-to-Text Orchestration"], summary="Streaming chat (SSE)")
async def ttt_chat_stream(body: TTTChatRequest):
    """Streaming chat — returns tokens as Server-Sent Events."""
    global REQUEST_COUNT
    REQUEST_COUNT += 1
    current_count = REQUEST_COUNT
    logger.info(f"\n[Request {current_count} START]")
    logger.info(f"╔════ TTT STREAM START ════╗")
    logger.info(f"║ TTT STREAM START")
    logger.info(f"║ USER: {body.message[:100]}")
    logger.info(f"╚══════════════════════════╝\n")
    async def event_generator():
        try:
            async for token in ttt.chat_stream(
                user_text=body.message,
                chat_id=body.chat_id,
                username=body.username,
                user_id=body.user_id,
                max_new_tokens=body.max_new_tokens,
                temperature=body.temperature,
                top_p=body.top_p,
            ):
                yield f"data: {token}\n\n"
        except Exception as e:
            logger.error(f"Stream Error (Req {current_count}): {e}")
            yield f"data: [ERROR] {str(e)}\n\n"
        finally:
            logger.info(f"[Request {current_count} FINISH]")
            yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/ttt/sessions", tags=["Text-to-Text Orchestration"], summary="List chat sessions (optionally filtered by username)")
async def ttt_list_sessions(username: Optional[str] = None):
    return ttt.list_sessions(username)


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


if __name__ == "__main__":
    import uvicorn
    from q1.factories.config import API_HOST, API_PORT
    uvicorn.run(app, host=API_HOST, port=API_PORT)
