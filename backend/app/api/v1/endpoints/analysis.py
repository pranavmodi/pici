from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.services.analysis_service import AnalysisService

router = APIRouter()


@router.post("/rankings")
async def analyze_chatgpt_rankings(
    firm_id: int,
    search_queries: list[str],
    db: Session = Depends(get_db)
):
    """Analyze ChatGPT rankings for firm and competitors"""
    try:
        analysis_service = AnalysisService(db)
        ranking_analysis = await analysis_service.analyze_chatgpt_rankings(
            firm_id, search_queries
        )
        return {
            "message": "Ranking analysis completed",
            "analysis_id": ranking_analysis.id,
            "rankings": ranking_analysis.rankings
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/rankings/{analysis_id}")
async def get_ranking_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """Get ranking analysis results"""
    analysis_service = AnalysisService(db)
    analysis = await analysis_service.get_ranking_analysis(analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis


@router.post("/website")
async def analyze_website(
    firm_id: int,
    website_url: str,
    db: Session = Depends(get_db)
):
    """Analyze firm website for SEO and improvements"""
    try:
        analysis_service = AnalysisService(db)
        website_analysis = await analysis_service.analyze_website(firm_id, website_url)
        return {
            "message": "Website analysis completed",
            "analysis_id": website_analysis.id,
            "seo_score": website_analysis.seo_score,
            "improvements": len(website_analysis.improvements)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))