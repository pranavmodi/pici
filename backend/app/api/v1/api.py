from fastapi import APIRouter

from backend.app.api.v1.endpoints import firms, competitors, analysis, recommendations

api_router = APIRouter()

api_router.include_router(firms.router, prefix="/firms", tags=["firms"])
api_router.include_router(competitors.router, prefix="/competitors", tags=["competitors"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])