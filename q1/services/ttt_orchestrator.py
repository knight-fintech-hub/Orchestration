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

from q1.factories.gpu_manager import gpu_manager
import q1.repositories.db as db
from q1.strategies.cot import build_cot_messages, parse_cot_response, CoTResult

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
        self._semaphore = asyncio.Semaphore(4) # Allow 4 concurrent batches
        self._worker_task: Optional[asyncio.Task] = None
        db.init_db()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def start(self):
        self._worker_task = asyncio.create_task(self._inference_worker())
        logger.info("TTTOrchestrator inference worker started.")
        # Pre-load model to GPU
        asyncio.create_task(self._preload_model())

    async def _preload_model(self):
        """Pre-load model into GPU manager."""
        try:
            logger.info(f"Pre-loading model '{MODEL_KEY}'...")
            # We use model_context to trigger the loader
            with gpu_manager.model_context(MODEL_KEY, self._loader, MODEL_MEMORY_GB) as md:
                logger.info(f"Model '{MODEL_KEY}' pre-loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to pre-load model '{MODEL_KEY}': {e}")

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
        tokenizer.padding_side = "left"  # Required for batching
        tokenizer.pad_token = tokenizer.eos_token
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
        MAX_BATCH_SIZE = 12
        BATCH_TIMEOUT_MS = 200
        
        while True:
            # Wait for the first job
            first_job = await self._queue.get()
            
            # If it's a direct task (like a streaming job closure), run it individually
            if callable(first_job):
                async def run_individual():
                    async with self._semaphore:
                        try:
                            await first_job()
                        except Exception as e:
                            logger.exception(f"Individual job error: {e}")
                        finally:
                            self._queue.task_done()
                
                asyncio.create_task(run_individual())
                continue

            # Otherwise, try to gather more batchable jobs
            jobs = [first_job]
            deadline = asyncio.get_event_loop().time() + (BATCH_TIMEOUT_MS / 1000.0)
            while len(jobs) < MAX_BATCH_SIZE:
                wait_time = deadline - asyncio.get_event_loop().time()
                if wait_time <= 0:
                    break
                try:
                    # Check if next item is also a dict (batchable)
                    # Note: we can't easily peek, so we just get and check
                    next_job = await asyncio.wait_for(self._queue.get(), timeout=wait_time)
                    if callable(next_job):
                        # Not batchable, push back? No, just start it individually
                        asyncio.create_task(self._run_individual_task(next_job))
                    else:
                        jobs.append(next_job)
                except asyncio.TimeoutError:
                    break

            # Start batch processing
            asyncio.create_task(self._scoped_batch_processor(jobs))

    async def _run_individual_task(self, task):
        async with self._semaphore:
            try:
                await task()
            except Exception as e:
                logger.exception(f"Individual job error: {e}")
            finally:
                self._queue.task_done()


    async def _scoped_batch_processor(self, jobs: List[dict]):
        """Runs a batch process with a semaphore to prevent too many parallel GPU calls."""
        async with self._semaphore:
            try:
                await self._process_batch(jobs)
            except Exception as e:
                logger.exception(f"Batch processor error: {e}")
            finally:
                for _ in range(len(jobs)):
                    self._queue.task_done()

    async def _process_batch(self, jobs: List[dict]):
        """Runs inference on a batch of jobs."""
        logger.info(f"Processing batch of {len(jobs)} jobs...")
        logger.info(f"🚀 Starting Parallel Batch Processing for {len(jobs)} users...")
        with gpu_manager.model_context(MODEL_KEY, self._loader, MODEL_MEMORY_GB) as md:
            tokenizer = md["tokenizer"]
            model = md["model"]

            # Prepare prompts
            batch_messages = []
            for job in jobs:
                chat_id = await asyncio.to_thread(self.get_or_create_session, job["chat_id"])
                route = detect_route(job["user_text"])
                messages = self._build_messages(chat_id, job["user_text"], route)
                job["chat_id"] = chat_id
                job["route"] = route
                batch_messages.append(messages)

            # Tokenize batch
            chat_texts = [tokenizer.apply_chat_template(m, tokenize=False, add_generation_prompt=True) for m in batch_messages]
            inputs = tokenizer(chat_texts, return_tensors="pt", padding=True, truncation=True)
            inputs = {k: v.to(model.device) for k, v in inputs.items()}
            
            # Determine max_new_tokens for the batch
            batch_max_new_tokens = max(job["max_new_tokens"] for job in jobs)
            batch_temp = jobs[0]["temperature"]
            batch_top_p = jobs[0]["top_p"]

            # CRITICAL: Move blocking generate to a thread so the event loop stays free!
            def run_generate():
                with torch.no_grad():
                    return model.generate(
                        **inputs,
                        max_new_tokens=batch_max_new_tokens,
                        temperature=batch_temp,
                        top_p=batch_top_p,
                        do_sample=True,
                        pad_token_id=tokenizer.eos_token_id,
                    )

            output_ids = await asyncio.to_thread(run_generate)

            # Decode results
            for i, job in enumerate(jobs):
                try:
                    input_len = inputs["input_ids"][i].shape[0]
                    new_tokens = output_ids[i][input_len:]
                    response = tokenizer.decode(new_tokens, skip_special_tokens=True)
                    cot = parse_cot_response(response)
                    
                    # Update DB asynchronously to not stall the batcher
                    def update_db():
                        db.add_message(job["chat_id"], "user", job["user_text"])
                        db.add_message(job["chat_id"], "assistant", cot.final_answer)
                        db.add_conversation(job["chat_id"], job["user_text"], cot.final_answer)
                    
                    await asyncio.to_thread(update_db)

                    result = {
                        "chat_id": job["chat_id"],
                        "route": job["route"].value,
                        "tokens_used": len(new_tokens),
                        **cot.to_dict(),
                    }
                    job["future"].set_result(result)
                except Exception as ex:
                    logger.error(f"Error processing job in batch: {ex}")
                    job["future"].set_exception(ex)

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
        
        job = {
            "user_text": user_text,
            "chat_id": chat_id,
            "max_new_tokens": max_new_tokens,
            "temperature": temperature,
            "top_p": top_p,
            "future": result_future
        }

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

                    def consume_streamer():
                        for token_text in streamer:
                            full_response.append(token_text)
                            loop.call_soon_threadsafe(token_queue.put_nowait, token_text)

                    # Run generation and consumption in threads to keep event loop free
                    gen_thread = threading.Thread(target=generate)
                    gen_thread.start()
                    
                    await asyncio.to_thread(consume_streamer)
                    await asyncio.to_thread(gen_thread.join)

                    complete = "".join(full_response)
                    cot = parse_cot_response(complete)
                    
                    def update_db():
                        db.add_message(sid, "user", user_text)
                        db.add_message(sid, "assistant", cot.final_answer)
                        db.add_conversation(sid, user_text, cot.final_answer)
                    
                    await asyncio.to_thread(update_db)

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
