"""
Prediction Market Novice Assistant - Backend Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.core.config import settings


def create_app() -> FastAPI:
    """Create FastAPI application"""
    app = FastAPI(
        title="Prediction Market Novice Assistant API",
        description="AI-powered Expected Value analysis for prediction markets",
        version="1.0.0",
    )
    
    # Add CORS middleware for frontend
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, restrict to your domain
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routes
    app.include_router(router, prefix="/api")
    
    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
                reload=True,
    )
