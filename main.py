"""
Main entry point for the FastAPI application.
"""
import uvicorn

from src.api.api import api_router
from src.core.app import create_app

# Create the FastAPI application
app = create_app()

# Include API router
app.include_router(api_router, prefix=app.state.settings.API_V1_STR)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
