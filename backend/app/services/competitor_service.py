from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from backend.app.models.firm import Firm
from backend.app.models.competitor import CompetitorAnalysis, Competitor
from backend.app.services.search_service import SearchService
from backend.app.services.openai_service import OpenAIService


class CompetitorService:
    def __init__(self, db: Session):
        self.db = db
        self.search_service = SearchService()
        self.openai_service = OpenAIService()

    async def analyze_competitors(self, firm_id: int) -> CompetitorAnalysis:
        """Run complete competitor analysis for a firm"""

        # Get firm data
        firm = self.db.query(Firm).filter(Firm.id == firm_id).first()
        if not firm:
            raise ValueError(f"Firm with id {firm_id} not found")

        # Create analysis record
        analysis = CompetitorAnalysis(
            firm_id=firm_id,
            status="in_progress",
            search_radius_miles=50,
            practice_areas_filter=firm.practice_areas or []
        )
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)

        try:
            # Step 1: Search for potential competitors
            search_results = await self.search_service.search_competitors(
                firm_location=firm.location,
                practice_areas=firm.practice_areas or ["personal injury"],
                search_radius=50
            )

            # Step 2: Use AI to analyze and filter competitors
            competitor_analysis_results = await self.openai_service.find_competitors(
                firm_name=firm.name,
                location=firm.location,
                practice_areas=firm.practice_areas or ["personal injury"],
                search_results=search_results
            )

            # Step 3: Save competitors to database
            competitors_created = []
            for comp_result in competitor_analysis_results:
                competitor = Competitor(
                    analysis_id=analysis.id,
                    name=comp_result.firm_name,
                    location=comp_result.location,
                    website=comp_result.website,
                    practice_areas=comp_result.practice_areas,
                    similarity_score=comp_result.similarity_score,
                    description=comp_result.reasoning,
                    data_source="ai_analysis"
                )
                self.db.add(competitor)
                competitors_created.append(competitor)

            # Step 4: Update analysis status
            analysis.status = "completed"
            analysis.competitors_found = len(competitors_created)
            analysis.completed_at = datetime.utcnow()
            analysis.analysis_summary = f"Found {len(competitors_created)} relevant competitors"

            self.db.commit()

            return analysis

        except Exception as e:
            # Mark analysis as failed
            analysis.status = "failed"
            analysis.analysis_summary = f"Analysis failed: {str(e)}"
            self.db.commit()
            raise

    async def get_competitors(self, firm_id: int) -> List[Dict[str, Any]]:
        """Get competitors for a firm from the most recent analysis"""

        # Get the most recent completed analysis
        analysis = self.db.query(CompetitorAnalysis).filter(
            CompetitorAnalysis.firm_id == firm_id,
            CompetitorAnalysis.status == "completed"
        ).order_by(CompetitorAnalysis.completed_at.desc()).first()

        if not analysis:
            return []

        # Get competitors for this analysis
        competitors = self.db.query(Competitor).filter(
            Competitor.analysis_id == analysis.id
        ).all()

        return [
            {
                "id": comp.id,
                "name": comp.name,
                "location": comp.location,
                "website": comp.website,
                "practice_areas": comp.practice_areas or [],
                "similarity_score": comp.similarity_score,
                "description": comp.description,
                "geographic_distance_miles": comp.geographic_distance_miles,
                "practice_area_overlap": comp.practice_area_overlap,
                "chatgpt_ranking_score": comp.chatgpt_ranking_score,
                "reviews_rating": comp.reviews_rating,
                "reviews_count": comp.reviews_count,
                "created_at": comp.created_at.isoformat() if comp.created_at else None
            }
            for comp in competitors
        ]

    async def get_analysis(self, analysis_id: int) -> Optional[Dict[str, Any]]:
        """Get detailed analysis results"""

        analysis = self.db.query(CompetitorAnalysis).filter(
            CompetitorAnalysis.id == analysis_id
        ).first()

        if not analysis:
            return None

        competitors = self.db.query(Competitor).filter(
            Competitor.analysis_id == analysis_id
        ).all()

        return {
            "id": analysis.id,
            "firm_id": analysis.firm_id,
            "status": analysis.status,
            "analysis_type": analysis.analysis_type,
            "search_radius_miles": analysis.search_radius_miles,
            "practice_areas_filter": analysis.practice_areas_filter,
            "competitors_found": analysis.competitors_found,
            "analysis_summary": analysis.analysis_summary,
            "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
            "completed_at": analysis.completed_at.isoformat() if analysis.completed_at else None,
            "competitors": [
                {
                    "id": comp.id,
                    "name": comp.name,
                    "location": comp.location,
                    "website": comp.website,
                    "practice_areas": comp.practice_areas or [],
                    "similarity_score": comp.similarity_score,
                    "description": comp.description,
                    "geographic_distance_miles": comp.geographic_distance_miles,
                    "practice_area_overlap": comp.practice_area_overlap,
                    "data_source": comp.data_source,
                    "search_query": comp.search_query
                }
                for comp in competitors
            ]
        }

    async def update_competitor_rankings(
        self,
        analysis_id: int,
        ranking_data: List[Dict[str, Any]]
    ):
        """Update competitors with ChatGPT ranking information"""

        competitors = self.db.query(Competitor).filter(
            Competitor.analysis_id == analysis_id
        ).all()

        # Create a mapping of competitor names to ranking scores
        ranking_map = {}
        for ranking in ranking_data:
            ranking_map[ranking.get("firm_name", "")] = ranking.get("score", 0)

        # Update competitors with ranking scores
        for competitor in competitors:
            if competitor.name in ranking_map:
                competitor.chatgpt_ranking_score = ranking_map[competitor.name]

        self.db.commit()

    async def calculate_competitive_metrics(self, analysis_id: int):
        """Calculate additional competitive metrics for all competitors in an analysis"""

        analysis = self.db.query(CompetitorAnalysis).filter(
            CompetitorAnalysis.id == analysis_id
        ).first()

        if not analysis:
            return

        firm = self.db.query(Firm).filter(Firm.id == analysis.firm_id).first()
        competitors = self.db.query(Competitor).filter(
            Competitor.analysis_id == analysis_id
        ).all()

        for competitor in competitors:
            # Calculate practice area overlap
            if firm.practice_areas and competitor.practice_areas:
                firm_areas = set(firm.practice_areas)
                comp_areas = set(competitor.practice_areas)
                overlap = len(firm_areas.intersection(comp_areas)) / len(firm_areas.union(comp_areas))
                competitor.practice_area_overlap = overlap

            # Calculate geographic distance (simplified - would need geocoding in real implementation)
            competitor.geographic_distance_miles = self._estimate_distance(
                firm.location, competitor.location
            )

        self.db.commit()

    def _estimate_distance(self, location1: str, location2: str) -> float:
        """Estimate distance between two locations (simplified implementation)"""

        # This is a very simplified implementation
        # In a real application, you would use geocoding and distance calculation APIs

        if location1.lower() == location2.lower():
            return 0.0

        # Check if they're in the same city/state
        if any(word in location2.lower() for word in location1.lower().split()):
            return 10.0  # Assume same city

        # Check if they're in the same state
        states = ["AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"]

        location1_state = None
        location2_state = None

        for state in states:
            if state in location1.upper():
                location1_state = state
            if state in location2.upper():
                location2_state = state

        if location1_state and location2_state:
            if location1_state == location2_state:
                return 100.0  # Same state, different city
            else:
                return 500.0  # Different state

        return 200.0  # Unknown, assume moderate distance