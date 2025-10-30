from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.services.recommendation_service import RecommendationService

router = APIRouter()


@router.post("/")
async def generate_recommendations(
    firm_id: int,
    analysis_type: str = "competitor",
    db: Session = Depends(get_db)
):
    """Generate AI-powered recommendations"""
    try:
        recommendation_service = RecommendationService(db)
        recommendations = await recommendation_service.generate_recommendations(
            firm_id, analysis_type
        )
        return {
            "message": "Recommendations generated successfully",
            "recommendation_id": recommendations.id,
            "recommendations": recommendations.recommendations
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{recommendation_id}")
async def get_recommendations(
    recommendation_id: int,
    db: Session = Depends(get_db)
):
    """Get recommendation details"""
    recommendation_service = RecommendationService(db)
    recommendations = await recommendation_service.get_recommendations(recommendation_id)
    if not recommendations:
        raise HTTPException(status_code=404, detail="Recommendations not found")
    return recommendations


@router.get("/firm/{firm_id}")
async def get_firm_recommendations(
    firm_id: int,
    db: Session = Depends(get_db)
):
    """Get all recommendations for a firm"""
    recommendation_service = RecommendationService(db)
    recommendations = await recommendation_service.get_firm_recommendations(firm_id)
    return {"recommendations": recommendations}