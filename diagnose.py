#!/usr/bin/env python
"""Diagnostic script to debug chat system issues."""

import sys
import os
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("DIAGNOSTIC: Chat System Startup")
print("=" * 60)

# Step 1: Check environment
print("\n✓ Step 1: Checking environment...")
from q1.factories.config import QWEN_MODEL_PATH, SMALLEST_AI_API_KEY, DEVNAGRI_API_KEY, API_HOST, API_PORT

print(f"  API Host: {API_HOST}:{API_PORT}")
print(f"  Model Path: {QWEN_MODEL_PATH}")
print(f"  Model exists: {os.path.exists(QWEN_MODEL_PATH)}")
print(f"  API Key configured: {bool(SMALLEST_AI_API_KEY and SMALLEST_AI_API_KEY != 'YOUR_API_KEY_HERE')}")

if not os.path.exists(QWEN_MODEL_PATH):
    print("  ❌ ERROR: Model path does not exist!")
    sys.exit(1)

# Step 2: Check imports
print("\n✓ Step 2: Checking imports...")
try:
    import torch
    print(f"  PyTorch: OK (version {torch.__version__})")
    print(f"  CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"  CUDA devices: {torch.cuda.device_count()}")
except Exception as e:
    print(f"  ❌ PyTorch error: {e}")
    sys.exit(1)

try:
    from transformers import AutoTokenizer, AutoModelForCausalLM
    print(f"  Transformers: OK")
except Exception as e:
    print(f"  ❌ Transformers error: {e}")
    sys.exit(1)

try:
    import fastapi
    print(f"  FastAPI: OK")
except Exception as e:
    print(f"  ❌ FastAPI error: {e}")
    sys.exit(1)

try:
    import pyodbc
    print(f"  PyODBC: OK")
except Exception as e:
    print(f"  ❌ PyODBC error: {e}")
    sys.exit(1)

# Step 3: Check database connection
print("\n✓ Step 3: Checking database...")
try:
    from q1.repositories import db
    db.init_db()
    print(f"  Database: OK (tables initialized)")
except Exception as e:
    print(f"  ⚠️ Database warning: {e}")
    print(f"  (Database is optional for chat endpoint)")

# Step 4: Check orchestrator
print("\n✓ Step 4: Checking orchestrator...")
try:
    from q1.services.ttt_orchestrator import TTTOrchestrator
    print(f"  TTTOrchestrator class: OK")
    print(f"  Methods: chat, chat_stream, list_sessions, get_session_history")
except Exception as e:
    print(f"  ❌ Orchestrator error: {e}")
    sys.exit(1)

# Step 5: Check CoT
print("\n✓ Step 5: Checking CoT...")
try:
    from q1.strategies.cot import parse_cot_response, CoTResult
    sample = """UNDERSTAND: Test
STEPS:
Step 1: Test
ANSWER: Result"""
    result = parse_cot_response(sample)
    print(f"  CoT parsing: OK")
    print(f"  Has 'steps' attribute: {hasattr(result, 'steps')}")
    print(f"  steps value: {result.steps}")
except Exception as e:
    print(f"  ❌ CoT error: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ ALL CHECKS PASSED - System is ready!")
print("=" * 60)
print("\nTo start the server, run:")
print("  python -m uvicorn q1.api:app --host 127.0.0.1 --port 1224 --reload")
print("\nThen test with:")
print("  curl -X POST http://127.0.0.1:1224/ttt/chat \\")
print("    -H 'Content-Type: application/json' \\")
print("    -d '{\"message\": \"Hello\"}'")
print("=" * 60)
