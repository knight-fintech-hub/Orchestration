#!/usr/bin/env python
"""
Chat API Startup Script
Starts the FastAPI server with proper error handling and logging.
"""

import sys
import os
import logging
from pathlib import Path

# Setup path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    print("\n" + "="*70)
    print("CHAT API STARTUP")
    print("="*70 + "\n")

    try:
        # Import and configure
        logger.info("Loading configuration...")
        from q1.factories.config import API_HOST, API_PORT
        logger.info(f"API will run at http://{API_HOST}:{API_PORT}")

        # Start FastAPI app
        logger.info("Starting FastAPI application...")
        import uvicorn
        from q1.api import app

        logger.info(f"🚀 Server starting on {API_HOST}:{API_PORT}")
        logger.info("Health check: http://localhost:1224/health")
        logger.info("Chat endpoint: POST http://localhost:1224/ttt/chat")
        logger.info("\nPress CTRL+C to stop")
        print()

        uvicorn.run(
            app,
            host=API_HOST,
            port=API_PORT,
            log_level="info",
            access_log=True
        )

    except Exception as e:
        logger.error(f"STARTUP FAILED: {e}", exc_info=True)
        print("\n" + "="*70)
        print("ERROR DETAILS:")
        print("="*70)
        print(f"Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check if port 1224 is already in use")
        print("2. Check if database is accessible (SQL Server)")
        print("3. Check if model path is correct in q1/.env")
        print("4. Check GPU/CUDA availability")
        print("\nFor more details, run: python diagnose.py")
        sys.exit(1)

if __name__ == "__main__":
    main()
