

import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
import json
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

# --- Step 2: Pass transcript to Qwen LLM for PII extraction ---
print("\n" + "=" * 80)
print("Step 2: PII Extraction via Qwen LLM")
print("=" * 80)

prompt = f"""
You are an AI assistant acting as a professional Gold Loan Agent.

Your role is to interact with customers, understand their requirements, and extract relevant information for processing a gold loan application.

From the given conversation or input text, extract and return structured JSON with the following details:

Customer Details:
- Full Name
- Mobile Number
- City
- Occupation

Loan Details:
- Requested Loan Amount
- Purpose of Loan
- Preferred Loan Tenure (in months)

Gold Details:
- Type of Gold (e.g., ornaments, coins)
- Estimated Weight (in grams)
- Purity (if mentioned, e.g., 22K, 24K)

Eligibility & Status:
- Existing Customer (Yes/No)
- Credit History Mentioned (Yes/No)
- Any Documents Mentioned (e.g., Aadhaar, PAN)

Agent Actions:
- Lead Qualification Status (Qualified / Not Qualified / Need More Info)
- Follow-up Required (Yes/No)
- Notes / Remarks

Instructions:
- If any field is missing, return null.
- Do not hallucinate or assume values.
- Extract only explicitly mentioned details.
- Output must be valid JSON format only.
- Keep responses concise and structured.

Input 
"""

# Prepare messages
messages = [
    {"role": "system", "content": "You are a helpful AI assistant that extracts structured data from bank statements."},
    {"role": "user", "content": prompt}
]

# Apply chat template
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

# Tokenize
model_inputs = tokenizer([text], return_tensors="pt").to(model.device)

print("\nGenerating response...")

# Generate
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=512,
    temperature=0.1,
    do_sample=True,
    top_p=0.9
)

# Decode
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]
response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]

print("\nLLM Response:")
print("=" * 80)
print(response)
print("=" * 80)

# Try to parse JSON
try:
    import re
    json_match = re.search(r'\{.*\}', response, re.DOTALL)
    if json_match:
        pii_data = json.loads(json_match.group(0))
        print("\nExtracted PII Data:")
        print(json.dumps(pii_data, indent=2))
except Exception as e:
    print(f"\nNote: Could not parse as JSON: {e}")

print("\n" + "=" * 80)
print("Test Complete!")
print("=" * 80)
