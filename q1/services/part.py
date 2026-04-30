

import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from q1.adapters.stt_client import transcribe_audio_sync

# --- STT config ---
SMALLEST_AI_API_KEY = os.environ.get("SMALLEST_AI_API_KEY", "YOUR_API_KEY_HERE")
AUDIO_FILE_PATH = os.environ.get("AUDIO_FILE_PATH", "sample_audio.wav")  # path to your audio file

# Model path - set via env var or update this to your local model path
model_path = os.environ.get("QWEN_MODEL_PATH", "/path/to/Qwen2.5-7B-Instruct")

print("=" * 80)
print("Loading Qwen Model with 4-bit Quantization")
print("=" * 80)

# Configure 4-bit quantization
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,                      # Enable 4-bit loading
    bnb_4bit_quant_type="nf4",              # Use NF4 quantization
    bnb_4bit_compute_dtype=torch.float16,   # Compute in FP16
    bnb_4bit_use_double_quant=True,         # Use double quantization for better compression
)

print("\n4-bit Quantization Config:")
print(f"  - Quantization Type: NF4")
print(f"  - Compute dtype: float16")
print(f"  - Double quantization: Enabled")
print(f"  - Expected memory reduction: ~75% compared to FP16")

# Load tokenizer
print("\nLoading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(
    model_path,
    trust_remote_code=True
)
print("✓ Tokenizer loaded")

# Load model with 4-bit quantization
print("\nLoading model with 4-bit quantization...")
print("(This may take 30-60 seconds on first load)")

model = AutoModelForCausalLM.from_pretrained(
    model_path,
    quantization_config=bnb_config,
    device_map=0,                    # Use GPU 0
    trust_remote_code=True
)

print("✓ Model loaded successfully!")

# Check model device and memory
print("\nModel Information:")
print(f"  - Device: {model.device}")
print(f"  - Quantized: Yes (4-bit)")

if torch.cuda.is_available():
    allocated = torch.cuda.memory_allocated(0) / (1024**3)
    reserved = torch.cuda.memory_reserved(0) / (1024**3)
    print(f"  - GPU Memory Allocated: {allocated:.2f} GB")
    print(f"  - GPU Memory Reserved: {reserved:.2f} GB")

# --- Step 1: Transcribe audio via Smallest AI Pulse STT ---
print("\n" + "=" * 80)
print("Step 1: Speech-to-Text via Smallest AI Pulse")
print("=" * 80)

print(f"\nTranscribing audio file: {AUDIO_FILE_PATH}")
sample_text = transcribe_audio_sync(
    audio_path=AUDIO_FILE_PATH,
    api_key=SMALLEST_AI_API_KEY,
)
print(f"✓ Transcript received ({len(sample_text)} chars):")
print(sample_text)

