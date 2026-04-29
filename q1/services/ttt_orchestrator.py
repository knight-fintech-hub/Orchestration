"""
Text-to-Text Orchestration Layer
---------------------------------
Features:
  1. Chain-of-Thought (CoT) prompt routing
  2. Per-session conversation history
  3. Async request queue with A6000 hardware acceleration
  4. Unified Batched Inference (Streaming + Non-Streaming)
"""

import asyncio
import logging
import re
import uuid
import threading
from datetime import datetime
from enum import Enum
from typing import AsyncIterator, Dict, List, Optional, Any

import torch
from transformers import TextIteratorStreamer, AutoTokenizer, AutoModelForCausalLM
from q1.factories.gpu_manager import gpu_manager
import q1.repositories.db as db
from q1.strategies.cot import build_cot_messages, parse_cot_response, CoTResult

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants & Enums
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

MODEL_KEY = "qwen-text-to-text"
MODEL_MEMORY_GB = 14.0  # FP16 7B model takes ~14GB

def detect_route(text: str) -> PromptRoute:
    lower = text.lower()
    for route, keywords in ROUTE_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            return route
    return PromptRoute.GENERAL

# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

class TTTOrchestrator:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self._queue: asyncio.Queue = asyncio.Queue()
        # High concurrency for A6000 (48GB VRAM)
        self._semaphore = asyncio.Semaphore(12) 
        self._worker_task: Optional[asyncio.Task] = None
        db.init_db()

    async def start(self):
        self._worker_task = asyncio.create_task(self._inference_worker())
        logger.info("TTTOrchestrator inference worker started.")
        asyncio.create_task(self._preload_model())

    async def _preload_model(self):
        try:
            logger.info(f"Pre-loading model '{MODEL_KEY}'...")
            with gpu_manager.model_context(MODEL_KEY, self._loader, MODEL_MEMORY_GB) as md:
                logger.info(f"Model '{MODEL_KEY}' pre-loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to pre-load model '{MODEL_KEY}': {e}")

    async def stop(self):
        if self._worker_task:
            self._worker_task.cancel()

    def _loader(self):
        """Loads the model in full FP16 with SDPA for A6000 optimization."""
        logger.info(f"🚀 Loading model in full FP16 Mode (High-End GPU Optimization)...")
        tokenizer = AutoTokenizer.from_pretrained(self.model_path, trust_remote_code=True)
        tokenizer.padding_side = "left"
        tokenizer.pad_token = tokenizer.eos_token

        model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="sdpa",
            torch_dtype=torch.float16,
            low_cpu_mem_usage=True
        )
        return {"model": model, "tokenizer": tokenizer}

    # ------------------------------------------------------------------
    # Worker Logic
    # ------------------------------------------------------------------

    async def _inference_worker(self):
        """Unified queue processor to handle concurrent stream and batch jobs."""
        MAX_BATCH_SIZE = 8
        BATCH_TIMEOUT_MS = 100
        
        while True:
            first_job = await self._queue.get()
            jobs = [first_job]
            
            deadline = asyncio.get_event_loop().time() + (BATCH_TIMEOUT_MS / 1000.0)
            while len(jobs) < MAX_BATCH_SIZE:
                wait_time = deadline - asyncio.get_event_loop().time()
                if wait_time <= 0: break
                try:
                    next_job = await asyncio.wait_for(self._queue.get(), timeout=wait_time)
                    jobs.append(next_job)
                except asyncio.TimeoutError:
                    break

            asyncio.create_task(self._scoped_batch_processor(jobs))

    async def _scoped_batch_processor(self, jobs: List[Any]):
        async with self._semaphore:
            try:
                tasks = []
                for job in jobs:
                    if callable(job):
                        tasks.append(job())
                    else:
                        tasks.append(self._process_single_dict_job(job))
                await asyncio.gather(*tasks)
            except Exception as e:
                logger.exception(f"Batch processor error: {e}")
            finally:
                for _ in range(len(jobs)):
                    self._queue.task_done()

    async def _process_single_dict_job(self, job: dict):
        """Processes a non-streaming single job in a batch context."""
        try:
            # We wrap it in a list to use the existing batch processor logic
            await self._process_batch([job])
        except Exception as e:
            job["future"].set_exception(e)

    async def _process_batch(self, jobs: List[dict]):
        """Standard batched inference for non-streaming requests."""
        import torch
        torch.backends.cuda.matmul.allow_tf32 = True
        
        with torch.inference_mode(), gpu_manager.model_context(MODEL_KEY, self._loader, MODEL_MEMORY_GB) as md:
            tokenizer = md["tokenizer"]
            model = md["model"]

            texts = []
            for j in jobs:
                route = detect_route(j["text"])
                messages = build_cot_messages(j["text"], domain_system_prompt=ROUTE_SYSTEM_PROMPTS[route])
                chat_text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
                texts.append(chat_text)

            inputs = tokenizer(texts, return_tensors="pt", padding=True).to(model.device)
            gen_kwargs = dict(
                **inputs,
                max_new_tokens=jobs[0].get("max_new_tokens", 512),
                temperature=jobs[0].get("temperature", 0.7),
                top_p=jobs[0].get("top_p", 0.9),
                do_sample=True,
                use_cache=True,
                pad_token_id=tokenizer.eos_token_id,
            )

            outputs = model.generate(**gen_kwargs)
            
            for i, job in enumerate(jobs):
                input_len = inputs.input_ids[i].shape[0]
                response_text = tokenizer.decode(outputs[i][input_len:], skip_special_tokens=True)
                cot = parse_cot_response(response_text)
                
                # Update DB
                sid = job["chat_id"] or str(uuid.uuid4())
                await asyncio.to_thread(db.create_session, sid) # Ensure session exists
                await asyncio.to_thread(db.add_message, sid, "user", job["text"])
                await asyncio.to_thread(db.add_message, sid, "assistant", cot.final_answer)

                job["future"].set_result({
                    "final_answer": cot.final_answer,
                    "thinking_steps": cot.thinking_steps,
                    "understanding": cot.understanding,
                    "chat_id": sid
                })

    # ------------------------------------------------------------------
    # Public APIs
    # ------------------------------------------------------------------

    async def chat(self, user_text: str, chat_id: Optional[str] = None, **kwargs) -> dict:
        loop = asyncio.get_running_loop()
        future = loop.create_future()
        job = {"text": user_text, "chat_id": chat_id, "future": future, **kwargs}
        await self._queue.put(job)
        return await future

    async def chat_stream(self, user_text: str, chat_id: Optional[str] = None, **kwargs) -> AsyncIterator[str]:
        loop = asyncio.get_running_loop()
        token_queue = asyncio.Queue()
        
        max_new_tokens = kwargs.get("max_new_tokens", 512)
        temperature = kwargs.get("temperature", 0.7)
        top_p = kwargs.get("top_p", 0.9)

        async def job_closure():
            try:
                # 1. Setup Session reliably
                sid = chat_id or str(uuid.uuid4())
                await asyncio.to_thread(db.create_session, sid) # Handles IF NOT EXISTS internally
                
                # 2. Prepare Prompt
                route = detect_route(user_text)
                messages = build_cot_messages(user_text, domain_system_prompt=ROUTE_SYSTEM_PROMPTS[route])

                torch.backends.cuda.matmul.allow_tf32 = True
                with torch.inference_mode(), gpu_manager.model_context(MODEL_KEY, self._loader, MODEL_MEMORY_GB) as md:
                    tokenizer = md["tokenizer"]
                    model = md["model"]

                    chat_text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
                    inputs = tokenizer(chat_text, return_tensors="pt").to(model.device)
                    streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)

                    gen_kwargs = dict(
                        **inputs,
                        streamer=streamer,
                        max_new_tokens=max_new_tokens,
                        temperature=temperature,
                        top_p=top_p,
                        do_sample=True,
                        use_cache=True,
                        pad_token_id=tokenizer.eos_token_id,
                    )

                    full_response = []
                    def generate():
                        model.generate(**gen_kwargs)

                    def consume():
                        for token in streamer:
                            full_response.append(token)
                            loop.call_soon_threadsafe(token_queue.put_nowait, token)

                    gen_thread = threading.Thread(target=generate)
                    gen_thread.start()
                    
                    await asyncio.to_thread(consume)
                    await asyncio.to_thread(gen_thread.join)

                    # 3. Post-processing
                    complete = "".join(full_response)
                    cot = parse_cot_response(complete)
                    await asyncio.to_thread(db.add_message, sid, "user", user_text)
                    await asyncio.to_thread(db.add_message, sid, "assistant", cot.final_answer)

            except Exception as e:
                logger.exception(f"Streaming error: {e}")
            finally:
                loop.call_soon_threadsafe(token_queue.put_nowait, None)

        await self._queue.put(job_closure)

        while True:
            token = await token_queue.get()
            if token is None: break
            yield token
