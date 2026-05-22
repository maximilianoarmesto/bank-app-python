"""
Application Entry Point

Starts the FastAPI server using Uvicorn.
Run directly with:
    python main.py

Or via Uvicorn CLI:
    uvicorn src.interfaces.http.app:app --reload --host 0.0.0.0 --port 8000
"""

import os

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "src.interfaces.http.app:app",
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", "8000")),
        reload=os.getenv("API_RELOAD", "true").lower() == "true",
        log_level="info",
    )
