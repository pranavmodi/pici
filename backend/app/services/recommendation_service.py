from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from backend.app.models.firm import Firm
from backend.app.models.analysis import Recommendation, RankingAnalysis, WebsiteAnalysis
from backend.app.models.competitor import CompetitorAnalysis
from backend.app.services.openai_service import OpenAIService


class RecommendationService:
    def __init__(self, db: Session):
        self.db = db
        self.openai_service = OpenAIService()

    async def generate_recommendations(
        self,
        firm_id: int,
        analysis_type: str = "competitor"
    ) -> Recommendation:
        """Generate AI-powered recommendations based on analyses"""

        # Get firm data
        firm = self.db.query(Firm).filter(Firm.id == firm_id).first()
        if not firm:
            raise ValueError(f"Firm with id {firm_id} not found")

        # Gather analysis data
        firm_data = await self._get_firm_data(firm)
        competitor_analysis = await self._get_latest_competitor_analysis(firm_id)
        ranking_analysis = await self._get_latest_ranking_analysis(firm_id)
        website_analysis = await self._get_latest_website_analysis(firm_id)

        # Generate recommendations using OpenAI
        recommendation_results = await self.openai_service.generate_recommendations(
            firm_data=firm_data,
            competitor_analysis=competitor_analysis,
            ranking_analysis=ranking_analysis,
            website_analysis=website_analysis
        )

        # Create recommendation record
        recommendation = Recommendation(
            firm_id=firm_id,
            recommendation_type=analysis_type,
            title="AI-Generated Strategic Recommendations",
            description="Comprehensive recommendations based on competitive analysis",
            recommendations=[
                {
                    "type": rec.recommendation_type,
                    "priority": rec.priority,
                    "title": rec.title,
                    "description": rec.description,
                    "expected_impact": rec.expected_impact,
                    "implementation_steps": rec.implementation_steps
                }
                for rec in recommendation_results
            ],
            reasoning={"analysis_sources": self._get_analysis_sources(firm_id)},
            priority_score=self._calculate_priority_score(recommendation_results),
            estimated_impact="high" if len(recommendation_results) > 5 else "medium",
            implementation_difficulty=self._assess_implementation_difficulty(recommendation_results)
        )

        self.db.add(recommendation)
        self.db.commit()
        self.db.refresh(recommendation)

        return recommendation

    async def get_recommendations(self, recommendation_id: int) -> Optional[Dict[str, Any]]:
        """Get recommendation details"""

        recommendation = self.db.query(Recommendation).filter(
            Recommendation.id == recommendation_id
        ).first()

        if not recommendation:
            return None

        return {
            "id": recommendation.id,
            "firm_id": recommendation.firm_id,
            "recommendation_type": recommendation.recommendation_type,
            "title": recommendation.title,
            "description": recommendation.description,
            "recommendations": recommendation.recommendations,
            "reasoning": recommendation.reasoning,
            "priority_score": recommendation.priority_score,
            "estimated_impact": recommendation.estimated_impact,
            "implementation_difficulty": recommendation.implementation_difficulty,
            "source_analysis_id": recommendation.source_analysis_id,
            "source_analysis_type": recommendation.source_analysis_type,
            "status": recommendation.status,
            "created_at": recommendation.created_at.isoformat() if recommendation.created_at else None,
            "updated_at": recommendation.updated_at.isoformat() if recommendation.updated_at else None
        }

    async def get_firm_recommendations(self, firm_id: int) -> List[Dict[str, Any]]:
        """Get all recommendations for a firm"""

        recommendations = self.db.query(Recommendation).filter(
            Recommendation.firm_id == firm_id
        ).order_by(Recommendation.created_at.desc()).all()

        return [
            {
                "id": rec.id,
                "recommendation_type": rec.recommendation_type,
                "title": rec.title,
                "description": rec.description,
                "priority_score": rec.priority_score,
                "estimated_impact": rec.estimated_impact,
                "implementation_difficulty": rec.implementation_difficulty,
                "status": rec.status,
                "created_at": rec.created_at.isoformat() if rec.created_at else None,
                "recommendation_count": len(rec.recommendations) if rec.recommendations else 0
            }
            for rec in recommendations
        ]

    async def update_recommendation_status(
        self,
        recommendation_id: int,
        status: str
    ) -> bool:
        """Update recommendation status (active, implemented, dismissed)"""

        recommendation = self.db.query(Recommendation).filter(
            Recommendation.id == recommendation_id
        ).first()

        if not recommendation:
            return False

        recommendation.status = status
        recommendation.updated_at = datetime.utcnow()

        self.db.commit()

        return True

    async def get_prioritized_recommendations(
        self,
        firm_id: int,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get top priority recommendations for a firm"""

        recommendations = self.db.query(Recommendation).filter(
            Recommendation.firm_id == firm_id,
            Recommendation.status == "active"
        ).order_by(Recommendation.priority_score.desc()).limit(limit).all()

        result = []
        for rec in recommendations:
            if rec.recommendations:
                # Extract individual recommendations and sort by priority
                individual_recs = rec.recommendations
                high_priority_recs = [r for r in individual_recs if r.get("priority") == "high"]
                medium_priority_recs = [r for r in individual_recs if r.get("priority") == "medium"]

                for high_rec in high_priority_recs[:3]:  # Top 3 high priority
                    result.append({
                        "recommendation_id": rec.id,
                        "type": high_rec.get("type"),
                        "title": high_rec.get("title"),
                        "description": high_rec.get("description"),
                        "priority": "high",
                        "expected_impact": high_rec.get("expected_impact"),
                        "implementation_steps": high_rec.get("implementation_steps", [])
                    })

                for medium_rec in medium_priority_recs[:2]:  # Top 2 medium priority
                    result.append({
                        "recommendation_id": rec.id,
                        "type": medium_rec.get("type"),
                        "title": medium_rec.get("title"),
                        "description": medium_rec.get("description"),
                        "priority": "medium",
                        "expected_impact": medium_rec.get("expected_impact"),
                        "implementation_steps": medium_rec.get("implementation_steps", [])
                    })

        return result[:limit]

    async def _get_firm_data(self, firm: Firm) -> Dict[str, Any]:
        """Get comprehensive firm data for analysis"""

        return {
            "id": firm.id,
            "name": firm.name,
            "location": firm.location,
            "website": firm.website,
            "practice_areas": firm.practice_areas or [],
            "description": firm.description,
            "contact_info": firm.contact_info or {}
        }

    async def _get_latest_competitor_analysis(self, firm_id: int) -> Optional[Dict[str, Any]]:
        """Get the latest competitor analysis data"""

        analysis = self.db.query(CompetitorAnalysis).filter(
            CompetitorAnalysis.firm_id == firm_id,
            CompetitorAnalysis.status == "completed"
        ).order_by(CompetitorAnalysis.completed_at.desc()).first()

        if not analysis:
            return None

        return {
            "analysis_id": analysis.id,
            "competitors_found": analysis.competitors_found,
            "analysis_summary": analysis.analysis_summary,
            "completed_at": analysis.completed_at.isoformat() if analysis.completed_at else None
        }

    async def _get_latest_ranking_analysis(self, firm_id: int) -> Optional[Dict[str, Any]]:
        """Get the latest ranking analysis data"""

        analysis = self.db.query(RankingAnalysis).filter(
            RankingAnalysis.firm_id == firm_id,
            RankingAnalysis.status == "completed"
        ).order_by(RankingAnalysis.completed_at.desc()).first()

        if not analysis:
            return None

        return {
            "analysis_id": analysis.id,
            "overall_score": analysis.overall_score,
            "search_queries": analysis.search_queries,
            "rankings": analysis.rankings,
            "insights": analysis.insights,
            "completed_at": analysis.completed_at.isoformat() if analysis.completed_at else None
        }

    async def _get_latest_website_analysis(self, firm_id: int) -> Optional[Dict[str, Any]]:
        """Get the latest website analysis data"""

        analysis = self.db.query(WebsiteAnalysis).filter(
            WebsiteAnalysis.firm_id == firm_id,
            WebsiteAnalysis.status == "completed"
        ).order_by(WebsiteAnalysis.completed_at.desc()).first()

        if not analysis:
            return None

        return {
            "analysis_id": analysis.id,
            "website_url": analysis.website_url,
            "seo_score": analysis.seo_score,
            "content_analysis": analysis.content_analysis,
            "improvements": analysis.improvements,
            "priority_actions": analysis.priority_actions,
            "completed_at": analysis.completed_at.isoformat() if analysis.completed_at else None
        }

    def _get_analysis_sources(self, firm_id: int) -> List[str]:
        """Get list of analysis sources used for recommendations"""

        sources = []

        # Check for completed analyses
        if self.db.query(CompetitorAnalysis).filter(
            CompetitorAnalysis.firm_id == firm_id,
            CompetitorAnalysis.status == "completed"
        ).first():
            sources.append("competitor_analysis")

        if self.db.query(RankingAnalysis).filter(
            RankingAnalysis.firm_id == firm_id,
            RankingAnalysis.status == "completed"
        ).first():
            sources.append("ranking_analysis")

        if self.db.query(WebsiteAnalysis).filter(
            WebsiteAnalysis.firm_id == firm_id,
            WebsiteAnalysis.status == "completed"
        ).first():
            sources.append("website_analysis")

        return sources

    def _calculate_priority_score(self, recommendation_results: List[Any]) -> float:
        """Calculate overall priority score for the recommendation set"""

        if not recommendation_results:
            return 0.0

        priority_weights = {"high": 3, "medium": 2, "low": 1}
        total_weight = 0
        count = 0

        for rec in recommendation_results:
            weight = priority_weights.get(rec.priority, 1)
            total_weight += weight
            count += 1

        return (total_weight / count) * 33.33 if count > 0 else 0.0  # Scale to 0-100

    def _assess_implementation_difficulty(self, recommendation_results: List[Any]) -> str:
        """Assess overall implementation difficulty"""

        if not recommendation_results:
            return "easy"

        difficulties = [len(rec.implementation_steps) for rec in recommendation_results]
        avg_steps = sum(difficulties) / len(difficulties)

        if avg_steps <= 3:
            return "easy"
        elif avg_steps <= 6:
            return "medium"
        else:
            return "hard"