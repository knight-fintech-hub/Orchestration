import gc
import logging
import threading
import time
from contextlib import contextmanager
from typing import Any, Dict, Optional

import torch

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GPUManager:
    """
    Manages a single loaded model at a time.
    Handles memory checks, cleanup, and thread-safe access.
    """

    def __init__(self):
        self.current_model: Optional[Any] = None
        self.current_model_key: Optional[str] = None
        self.lock = threading.RLock()

    # ------------------------------------------------------------------
    # Memory helpers
    # ------------------------------------------------------------------

    def get_gpu_memory_info(self) -> Dict[str, float]:
        if torch.cuda.is_available():
            total = torch.cuda.get_device_properties(0).total_memory
            allocated = torch.cuda.memory_allocated(0)
            return {
                "total_gb": total / 1024**3,
                "allocated_gb": allocated / 1024**3,
                "free_gb": (total - allocated) / 1024**3,
            }
        return {"total_gb": 0.0, "allocated_gb": 0.0, "free_gb": 0.0}

    def validate_gpu_available(self) -> bool:
        """Validate GPU is available and has sufficient memory."""
        if not torch.cuda.is_available():
            logger.error("❌ CUDA/GPU not available!")
            return False

        info = self.get_gpu_memory_info()
        logger.info(f"✅ GPU available: {info['total_gb']:.2f}GB total, {info['free_gb']:.2f}GB free")

        if info['total_gb'] < 10:
            logger.warning(f"⚠️ Low GPU memory: {info['total_gb']:.2f}GB (recommended: 10GB+)")

        return True

    def clear_gpu_memory(self):
        with self.lock:
            logger.info("Clearing GPU memory...")
            if self.current_model is not None:
                del self.current_model
                self.current_model = None
                self.current_model_key = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.synchronize()
            gc.collect()
            info = self.get_gpu_memory_info()
            logger.info(f"GPU memory cleared. Free: {info['free_gb']:.2f} GB")

    # ------------------------------------------------------------------
    # Model loading
    # ------------------------------------------------------------------

    def load_model(self, model_key: str, loader_fn, memory_requirement_gb: float = 10.0, timeout_seconds: float = 120) -> Any:
        """
        Load a model if not already loaded.
        - model_key: unique string identifying this model
        - loader_fn: callable() -> model object
        - memory_requirement_gb: minimum free GPU memory required
        - timeout_seconds: max time to wait for model load
        """
        with self.lock:
            if self.current_model_key == model_key and self.current_model is not None:
                logger.info(f"Model '{model_key}' already loaded, reusing.")
                return self.current_model

            # Different model is loaded — evict it first
            if self.current_model is not None:
                logger.info(f"Evicting model '{self.current_model_key}' to load '{model_key}'.")
                self.clear_gpu_memory()

            # Memory check
            info = self.get_gpu_memory_info()
            if info["free_gb"] < memory_requirement_gb:
                logger.warning(
                    f"Low GPU memory before load: {info['free_gb']:.2f} GB free, "
                    f"{memory_requirement_gb} GB required. Attempting cleanup."
                )
                self.clear_gpu_memory()
                info = self.get_gpu_memory_info()
                if info["free_gb"] < memory_requirement_gb:
                    raise RuntimeError(
                        f"Insufficient GPU memory. Required: {memory_requirement_gb} GB, "
                        f"Available: {info['free_gb']:.2f} GB"
                    )

            logger.info(f"Loading model '{model_key}' (timeout: {timeout_seconds}s)...")
            start_time = time.time()
            try:
                self.current_model = loader_fn()
                load_time = time.time() - start_time

                if load_time > timeout_seconds:
                    logger.warning(f"⚠️ Model load took {load_time:.1f}s (timeout was {timeout_seconds}s)")
                else:
                    logger.info(f"✅ Model loaded in {load_time:.1f}s")

                self.current_model_key = model_key
                info = self.get_gpu_memory_info()
                logger.info(f"Model '{model_key}' ready. GPU used: {info['allocated_gb']:.2f} GB / {info['total_gb']:.2f} GB")
                return self.current_model
            except Exception as e:
                logger.error(f"❌ Failed to load model after {time.time() - start_time:.1f}s: {e}")
                raise

    # ------------------------------------------------------------------
    # Context manager
    # ------------------------------------------------------------------

    @contextmanager
    def model_context(self, model_key: str, loader_fn, memory_requirement_gb: float = 10.0, clear_after_use: bool = False, timeout_seconds: float = 120):
        """
        Context manager that yields the loaded model.
        Optionally clears GPU memory after the block exits.
        """
        try:
            model = self.load_model(model_key, loader_fn, memory_requirement_gb, timeout_seconds)
            yield model
        except Exception:
            logger.exception(f"Error in model_context for '{model_key}'")
            raise
        finally:
            if clear_after_use:
                self.clear_gpu_memory()


# Singleton
gpu_manager = GPUManager()
