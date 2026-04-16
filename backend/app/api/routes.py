"""
API Routes for the Prediction Market Assistant
"""
from fastapi import APIRouter, HTTPException
from app.models.schemas import AnalysisRequest, AnalysisResponse
from app.services.ai_analyst import AIAnalyst

router = APIRouter()

# Create a shared analyst instance
# In production, this could be dependency injected with lifespan
analyst = AIAnalyst()


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "prediction-market-assistant"}


@router.post("/analyze/url", response_model=AnalysisResponse)
async def analyze_market_url(request: AnalysisRequest):
    """Analyze a prediction market from URL"""
    result = await analyst.analyze_url(request)
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)
    return result


@router.post("/analyze/question", response_model=AnalysisResponse)
async def analyze_question(request: AnalysisRequest):
    """Analyze a natural language question with optional market price"""
    if not request.question:
        raise HTTPException(status_code=400, detail="Question is required")
    
    result = await analyst.analyze_question(request)
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)
    return result


@router.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    await analyst.close()
