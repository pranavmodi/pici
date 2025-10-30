from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.app.core.database import get_db
from backend.app.services.competitor_service import CompetitorService

router = APIRouter()


@router.post("/analyze")
async def analyze_competitors(
    firm_id: int,
    db: Session = Depends(get_db)
):
    """Analyze competitors for a given firm"""
    try:
        competitor_service = CompetitorService(db)
        analysis = await competitor_service.analyze_competitors(firm_id)
        return {
            "message": "Competitor analysis completed",
            "analysis_id": analysis.id,
            "competitors_found": len(analysis.competitors)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{firm_id}")
async def get_competitors(
    firm_id: int,
    db: Session = Depends(get_db)
):
    """Get competitors for a firm"""
    competitor_service = CompetitorService(db)
    competitors = await competitor_service.get_competitors(firm_id)
    return {"competitors": competitors}


@router.get("/{firm_id}/analysis/{analysis_id}")
async def get_competitor_analysis(
    firm_id: int,
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed competitor analysis"""
    competitor_service = CompetitorService(db)
    analysis = await competitor_service.get_analysis(analysis_id)
    if not analysis or analysis.firm_id != firm_id:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis