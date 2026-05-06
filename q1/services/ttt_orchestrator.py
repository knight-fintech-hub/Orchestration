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
from pathlib import Path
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

def _load_specialist_prompt() -> str:
    """Load comprehensive specialist prompt from file"""
    try:
        with open("q1/prompts/loan_specialist.md", "r") as f:
            return f.read()
    except FileNotFoundError:
        logger.warning("specialist prompt not found, using fallback")
        return (
            "You are a Financial Assistance Specialist. "
            "Your role is to understand customer needs and provide helpful guidance. "
            "Think step by step before answering. "
            "Be warm, respectful, and professional."
        )


GENERAL_SYSTEM_PROMPT = """You are a knowledgeable and helpful Financial Assistant AI.

You can assist customers with any financial topic including:
- All types of loans: home loans, personal loans, car loans, education loans, business loans, gold loans, and more
- Banking products and services
- Investment and savings advice
- Insurance queries
- Credit scores and eligibility
- EMI calculations and repayment planning
- General financial planning

## Communication Style
- Be warm, professional, and clear
- Keep responses concise and easy to understand
- Ask clarifying questions when needed
- Provide accurate, helpful information
- Never make false promises or misleading claims

## Formatting Data & Tables
- When asked for a list or dataset of rates, output ONLY the requested Markdown table without any conversational filler, apologies, or disclaimers (like "Here is a simplified example..." or "I cannot provide exact rates").
- Use precise, lowercase column names exactly as requested (e.g., `bank_name`, `loan_type`, `interest_rate (%)`).
- Format interest rates as realistic ranges (e.g., `8.50 - 10.15`) instead of single percentages.
- Include a descriptive Markdown header above the table with an emoji (e.g., `📊 Bank Loan Interest Rates Dataset (India – 2026 Approx)`).
"""

ROUTE_SYSTEM_PROMPTS: Dict[PromptRoute, str] = {
    PromptRoute.GENERAL: GENERAL_SYSTEM_PROMPT,
    PromptRoute.EXTRACTION: (
        "You are a data extraction specialist. "
        "Extract structured information from the provided text and return valid JSON only. "
        "Think step by step to identify all relevant fields."
    ),
    PromptRoute.SUMMARIZE: (
        "You are a summarization assistant. "
        "Provide concise, accurate summaries. Think step by step."
    ),
    PromptRoute.GOLD_LOAN: _load_specialist_prompt(),
}

ROUTE_KEYWORDS: Dict[PromptRoute, List[str]] = {
    PromptRoute.GOLD_LOAN: [
        "gold loan", "gold ornament", "gold jewellery", "gold jewelry",
        "gold pledge", "gold mortgage", "gold as collateral",
    ],
    PromptRoute.EXTRACTION: ["extract", "parse", "json", "structured", "fields", "ocr"],
    PromptRoute.SUMMARIZE:  ["summarize", "summary", "brief", "tldr", "shorten"],
}

MODEL_KEY = "qwen-text-to-text"
MODEL_MEMORY_GB = 14.0  # FP16 7B model takes ~14GB

def detect_route(text: str) -> PromptRoute:
    """Route detection based on keywords"""
    lower = text.lower()

    for route in [PromptRoute.GOLD_LOAN, PromptRoute.EXTRACTION, PromptRoute.SUMMARIZE]:
        keywords = ROUTE_KEYWORDS.get(route, [])
        if any(kw in lower for kw in keywords):
            return route

    return PromptRoute.GENERAL

# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

class TTTOrchestrator:F
    def __init__(self, model_path: str):
        self.model_path = Path(model_path)
        self._queue: asyncio.Queue = asyncio.Queue()
        # Optimized concurrency for A6000 (48GB VRAM) - increased from 12 to 20
        self._semaphore = asyncio.Semaphore(20) 
        self._worker_task: Optional[asyncio.Task] = None
        db.init_db()

    async def start(self):
        self._worker_task = asyncio.create_task(self._inference_worker())
        logger.info("TTTOrchestrator inference worker started.")
        # CRITICAL: Block until model is fully loaded before accepting requests
        await self._preload_model()
        logger.info("✅ Model preloaded and ready to serve requests!")

    async def _preload_model(self):
        try:
            logger.info(f"Pre-loading model '{MODEL_KEY}'...")
            with gpu_manager.model_context(MODEL_KEY, self._loader, MODEL_MEMORY_GB) as md:
                logger.info(f"Model '{MODEL_KEY}' pre-loaded successfully.")
                # Warm-up: Run a small inference to initialize GPU kernels
                await self._warmup_inference(md)
        except Exception as e:
            logger.error(f"Failed to pre-load model '{MODEL_KEY}': {e}")

    async def _warmup_inference(self, model_data: dict):
        """Run a small warm-up inference to initialize GPU kernels and CUDA cache"""
        try:
            logger.info("Running warm-up inference...")
            tokenizer = model_data["tokenizer"]
            model = model_data["model"]
            
            # Small warm-up prompt
            warmup_text = "Hello"
            messages = [{"role": "user", "content": warmup_text}]
            chat_text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            inputs = tokenizer(chat_text, return_tensors="pt").to(model.device)
            
            # Run inference
            with torch.inference_mode():
                _ = model.generate(
                    **inputs,
                    max_new_tokens=10,
                    temperature=0.7,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id,
                )
            
            logger.info("✅ Warm-up inference completed. GPU kernels initialized.")
        except Exception as e:
            logger.warning(f"Warm-up inference failed (non-critical): {e}")

    async def stop(self):
        if self._worker_task:
            self._worker_task.cancel()

    def _loader(self):
        """Loads the model in full FP16 with SDPA for A6000 optimization."""
        logger.info(f"🚀 Loading model in full FP16 Mode (High-End GPU Optimization)...")
        # Use str with forward slashes + local_files_only to bypass HF repo ID validation
        model_path_str = str(self.model_path).replace("\\", "/")
        tokenizer = AutoTokenizer.from_pretrained(
            model_path_str, trust_remote_code=True, local_files_only=True
        )
        tokenizer.padding_side = "left"
        tokenizer.pad_token = tokenizer.eos_token

        model = AutoModelForCausalLM.from_pretrained(
            model_path_str,
            device_map="auto",
            trust_remote_code=True,
            attn_implementation="sdpa",
            torch_dtype=torch.float16,
            low_cpu_mem_usage=True,
            local_files_only=True,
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
                username = job.get("username", "anonymous")
                user_id = job.get("user_id", None)
                await asyncio.to_thread(db.create_session, sid, username, user_id) # Ensure session exists
                await asyncio.to_thread(db.add_message, sid, "user", job["text"])
                await asyncio.to_thread(db.add_message, sid, "assistant", cot.final_answer)
                await asyncio.to_thread(db.add_conversation, sid, job["text"], cot.final_answer, user_id)

                job["future"].set_result({
                    "final_answer": cot.final_answer,
                    "thinking_steps": cot.steps,
                    "understanding": cot.understanding,
                    "chat_id": sid,
                    "username": username
                })

    # ------------------------------------------------------------------
    # Public APIs
    # ------------------------------------------------------------------

    async def chat(self, user_text: str, chat_id: Optional[str] = None, username: str = "anonymous", user_id: Optional[str] = None, **kwargs) -> dict:
        loop = asyncio.get_running_loop()
        future = loop.create_future()
        job = {"text": user_text, "chat_id": chat_id, "username": username, "user_id": user_id, "future": future, **kwargs}
        await self._queue.put(job)
        return await future

    async def chat_stream(self, user_text: str, chat_id: Optional[str] = None, username: str = "anonymous", user_id: Optional[str] = None, **kwargs) -> AsyncIterator[str]:
        """Optimized streaming: Direct execution without queue for minimal TTFT"""
        import time
        start_time = time.time()
        loop = asyncio.get_running_loop()
        token_queue = asyncio.Queue()

        max_new_tokens = kwargs.get("max_new_tokens", 512)
        temperature = kwargs.get("temperature", 0.7)
        top_p = kwargs.get("top_p", 0.9)

        async def run_inference():
            """Run inference directly without queue bottleneck"""
            try:
                # 1. Setup Session
                sid = chat_id or str(uuid.uuid4())
                await asyncio.to_thread(db.create_session, sid, username, user_id)

                # 2. Prepare Prompt
                route = detect_route(user_text)
                messages = build_cot_messages(user_text, domain_system_prompt=ROUTE_SYSTEM_PROMPTS[route])

                logger.info(f"⏱️ [{sid[:8]}] Prompt prep took: {time.time() - start_time:.3f}s")

                torch.backends.cuda.matmul.allow_tf32 = True

                # Acquire semaphore for concurrency control
                sem_acquire_time = time.time()
                async with self._semaphore:
                    logger.info(f"⏱️ [{sid[:8]}] Semaphore wait: {time.time() - sem_acquire_time:.3f}s")
                    infer_start = time.time()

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
                        answer_buffer = ""
                        answer_started = False
                        ANSWER_TAG = "ANSWER:"

                        def generate():
                            model.generate(**gen_kwargs)

                        def consume():
                            nonlocal answer_buffer, answer_started
                            for token in streamer:
                                full_response.append(token)
                                if answer_started:
                                    # Already past ANSWER: — stream directly
                                    loop.call_soon_threadsafe(token_queue.put_nowait, token)
                                else:
                                    answer_buffer += token
                                    idx = answer_buffer.upper().find(ANSWER_TAG)
                                    if idx != -1:
                                        answer_started = True
                                        # Emit everything after "ANSWER:"
                                        after = answer_buffer[idx + len(ANSWER_TAG):]
                                        if after.strip():
                                            loop.call_soon_threadsafe(token_queue.put_nowait, after.lstrip("\n"))
                                        answer_buffer = ""

                        gen_thread = threading.Thread(target=generate)
                        gen_thread.start()

                        await asyncio.to_thread(consume)
                        await asyncio.to_thread(gen_thread.join)

                        logger.info(f"⏱️ [{sid[:8]}] Inference took: {time.time() - infer_start:.3f}s")

                        # 3. Post-processing
                        complete = "".join(full_response)
                        cot = parse_cot_response(complete)
                        
                        # Fallback: If ANSWER: tag was missing, nothing was streamed. Emit the raw fallback answer.
                        if not answer_started and cot.final_answer.strip():
                            loop.call_soon_threadsafe(token_queue.put_nowait, cot.final_answer)

                        await asyncio.to_thread(db.add_message, sid, "user", user_text)
                        await asyncio.to_thread(db.add_message, sid, "assistant", cot.final_answer)
                        await asyncio.to_thread(db.add_conversation, sid, user_text, cot.final_answer, user_id)
                        logger.info(f"✅ Stream completed for chat_id={sid}, tokens={len(full_response)}, total={time.time() - start_time:.3f}s")

            except Exception as e:
                logger.exception(f"Streaming error: {e}")
            finally:
                loop.call_soon_threadsafe(token_queue.put_nowait, None)

        # Start inference immediately (no queue wait!)
        logger.info(f"⏱️ Starting inference task (queue bypass)")
        asyncio.create_task(run_inference())

        # Stream tokens as they arrive
        while True:
            token = await token_queue.get()
            if token is None: break
            yield token

    def list_sessions(self, username: Optional[str] = None):
        """Get chat sessions, optionally filtered by user."""
        return db.list_sessions(username)

    def get_session_history(self, chat_id: str) -> Optional[List[Dict]]:
        """Get chat history for a session."""
        if not db.session_exists(chat_id):
            return None
        return db.get_messages(chat_id)
