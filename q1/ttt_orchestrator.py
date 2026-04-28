"""
Text-to-Text Orchestration Layer
---------------------------------
Features:
  1. Chain-of-Thought (CoT) prompt routing
  2. Per-session conversation history
  3. Async request queue (single GPU, no concurrent inference)
  4. Streaming token generation
"""

import asyncio
import logging
import re
import uuid
from datetime import datetime
from enum import Enum
from typing import AsyncIterator, Dict, List, Optional

import torch
from transformers import TextIteratorStreamer
import threading

from q1.gpu_manager import gpu_manager
import q1.db as db
from q1.cot import build_cot_messages, parse_cot_response, CoTResult

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Prompt routing — maps intent keywords to system prompts
# ---------------------------------------------------------------------------

class PromptRoute(Enum):
    GOLD_LOAN    = "gold_loan"
    GENERAL      = "general"
    EXTRACTION   = "extraction"
    SUMMARIZE    = "summarize"

ROUTE_SYSTEM_PROMPTS: Dict[PromptRoute, str] = {
    PromptRoute.GOLD_LOAN: (
        "You are a professional Gold Loan Agent AI. "
        "Help customers with gold loan queries, eligibility, interest rates, and documentation. "
        "Think step by step before answering."
    ),
    PromptRoute.EXTRACTION: (
        "You are a data extraction specialist. "
        "Extract structured information from the provided text and return valid JSON only. "
        "Think step by step to identify all relevant fields."
    ),
    PromptRoute.SUMMARIZE: (
        "You are a summarization assistant. "
        "Provide concise, accurate summaries. Think step by step."
    ),
    PromptRoute.GENERAL: (
        "You are a helpful AI assistant. "
        "Think step by step before providing your answer."
    ),
}

ROUTE_KEYWORDS: Dict[PromptRoute, List[str]] = {
    PromptRoute.GOLD_LOAN:  ["gold", "loan", "ornament", "purity", "carat", "ltv", "emi", "pledge"],
    PromptRoute.EXTRACTION: ["extract", "parse", "json", "structured", "fields", "ocr"],
    PromptRoute.SUMMARIZE:  ["summarize", "summary", "brief", "tldr", "shorten"],
}


def detect_route(text: str) -> PromptRoute:
    lower = text.lower()
    for route, keywords in ROUTE_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            return route
    return PromptRoute.GENERAL


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

MODEL_KEY = "qwen-text-to-text"
MODEL_MEMORY_GB = 10.0


class TTTOrchestrator:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self._queue: asyncio.Queue = asyncio.Queue()
        self._worker_task: Optional[asyncio.Task] = None
        db.init_db()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def start(self):
        self._worker_task = asyncio.create_task(self._inference_worker())
        logger.info("TTTOrchestrator inference worker started.")

    async def stop(self):
        if self._worker_task:
            self._worker_task.cancel()

    # ------------------------------------------------------------------
    # Session management — backed by SQL Server
    # ------------------------------------------------------------------

    def get_or_create_session(self, chat_id: Optional[str]) -> str:
        if not chat_id or not db.session_exists(chat_id):
            chat_id = chat_id or str(uuid.uuid4())
            db.create_session(chat_id)
        return chat_id

    def list_sessions(self):
        return db.list_sessions()

    def get_session_history(self, chat_id: str):
        if not db.session_exists(chat_id):
            return None
        return db.get_messages(chat_id)

    def delete_session(self, chat_id: str) -> bool:
        return db.delete_session(chat_id)

    # ------------------------------------------------------------------
    # Prompt building with CoT + routing
    # ------------------------------------------------------------------

    def _build_messages(self, chat_id: str, user_text: str, route: PromptRoute):
        domain_prompt = ROUTE_SYSTEM_PROMPTS[route]
        history = db.get_messages(chat_id, limit=20)
        chat_history = [{"role": m["role"], "content": m["content"]} for m in history]
        return build_cot_messages(user_text, chat_history=chat_history, domain_system_prompt=domain_prompt)

    # ------------------------------------------------------------------
    # Model loader (passed to gpu_manager)
    # ------------------------------------------------------------------

    def _loader(self):
        from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
        bnb = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
        ) if torch.cuda.is_available() else None

        tokenizer = AutoTokenizer.from_pretrained(self.model_path, trust_remote_code=True)
        model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            quantization_config=bnb,
            device_map="auto",
            trust_remote_code=True,
        )
        return {"model": model, "tokenizer": tokenizer}

    # ------------------------------------------------------------------
    # Inference worker — processes queue one at a time
    # ------------------------------------------------------------------

    async def _inference_worker(self):
        while True:
            job = await self._queue.get()
            try:
                await job()
            except Exception as e:
                logger.exception(f"Inference worker error: {e}")
            finally:
                self._queue.task_done()

    # ------------------------------------------------------------------
    # Non-streaming inference
    # ------------------------------------------------------------------

    async def chat(
        self,
        user_text: str,
        chat_id: Optional[str] = None,
        max_new_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> dict:
        result_future: asyncio.Future = asyncio.get_event_loop().create_future()
        request_chat_id = chat_id

        async def job():
            try:
                chat_id = self.get_or_create_session(request_chat_id)
                route = detect_route(user_text)
                messages = self._build_messages(chat_id, user_text, route)

                with gpu_manager.model_context(MODEL_KEY, self._loader, MODEL_MEMORY_GB) as md:
                    tokenizer = md["tokenizer"]
                    model = md["model"]

                    chat_text = tokenizer.apply_chat_template(
                        messages, tokenize=False, add_generation_prompt=True
                    )
                    inputs = tokenizer([chat_text], return_tensors="pt")
                    inputs = {k: v.to(model.device) for k, v in inputs.items()}
                    input_len = inputs["input_ids"].shape[1]

                    with torch.no_grad():
                        output_ids = model.generate(
                            **inputs,
                            max_new_tokens=max_new_tokens,
                            temperature=temperature,
                            top_p=top_p,
                            do_sample=True,
                            pad_token_id=tokenizer.eos_token_id,
                        )

                    new_tokens = output_ids[0][input_len:]
                    response = tokenizer.decode(new_tokens, skip_special_tokens=True)
                    cot = parse_cot_response(response)

                db.add_message(chat_id, "user", user_text)
                db.add_message(chat_id, "assistant", cot.final_answer)
                db.add_conversation(chat_id, user_text, cot.final_answer)

                result_future.set_result({
                    "chat_id": chat_id,
                    "route": route.value,
                    "tokens_used": len(new_tokens),
                    "gpu_memory": gpu_manager.get_gpu_memory_info(),
                    **cot.to_dict(),
                })
            except Exception as e:
                result_future.set_exception(e)

        await self._queue.put(job)
        return await result_future

    # ------------------------------------------------------------------
    # Streaming inference
    # ------------------------------------------------------------------

    async def chat_stream(
        self,
        user_text: str,
        chat_id: Optional[str] = None,
        max_new_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> AsyncIterator[str]:
        token_queue: asyncio.Queue = asyncio.Queue()
        loop = asyncio.get_event_loop()

        async def job():
            try:
                sid = self.get_or_create_session(chat_id)
                route = detect_route(user_text)
                messages = self._build_messages(sid, user_text, route)

                with gpu_manager.model_context(MODEL_KEY, self._loader, MODEL_MEMORY_GB) as md:
                    tokenizer = md["tokenizer"]
                    model = md["model"]

                    chat_text = tokenizer.apply_chat_template(
                        messages, tokenize=False, add_generation_prompt=True
                    )
                    inputs = tokenizer([chat_text], return_tensors="pt")
                    inputs = {k: v.to(model.device) for k, v in inputs.items()}

                    streamer = TextIteratorStreamer(
                        tokenizer, skip_prompt=True, skip_special_tokens=True
                    )

                    gen_kwargs = dict(
                        **inputs,
                        streamer=streamer,
                        max_new_tokens=max_new_tokens,
                        temperature=temperature,
                        top_p=top_p,
                        do_sample=True,
                        pad_token_id=tokenizer.eos_token_id,
                    )

                    full_response = []

                    def generate():
                        with torch.no_grad():
                            model.generate(**gen_kwargs)

                    thread = threading.Thread(target=generate)
                    thread.start()

                    for token_text in streamer:
                        full_response.append(token_text)
                        loop.call_soon_threadsafe(token_queue.put_nowait, token_text)

                    thread.join()

                    complete = "".join(full_response)
                    cot = parse_cot_response(complete)
                    db.add_message(sid, "user", user_text)
                    db.add_message(sid, "assistant", cot.final_answer)
                    db.add_conversation(sid, user_text, cot.final_answer)

                loop.call_soon_threadsafe(token_queue.put_nowait, None)
            except Exception as e:
                loop.call_soon_threadsafe(token_queue.put_nowait, None)
                logger.exception(f"Streaming error: {e}")

        await self._queue.put(job)

        while True:
            token = await token_queue.get()
            if token is None:
                break
            yield token
