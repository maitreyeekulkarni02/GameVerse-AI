"""
Convenience entrypoint to run the GameVerse AI backend locally.

Usage:
    python run.py
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
