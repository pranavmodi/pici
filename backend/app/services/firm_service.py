from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from backend.app.models.firm import Firm


class FirmService:
    def __init__(self, db: Session):
        self.db = db

    async def create_firm(self, firm_data: Dict[str, Any]) -> Firm:
        """Create a new firm"""

        firm = Firm(
            name=firm_data.get("name"),
            location=firm_data.get("location"),
            website=firm_data.get("website"),
            practice_areas=firm_data.get("practice_areas", []),
            description=firm_data.get("description"),
            contact_info=firm_data.get("contact_info", {})
        )

        self.db.add(firm)
        self.db.commit()
        self.db.refresh(firm)

        return firm

    async def get_firm(self, firm_id: int) -> Optional[Dict[str, Any]]:
        """Get firm by ID"""

        firm = self.db.query(Firm).filter(Firm.id == firm_id).first()

        if not firm:
            return None

        return {
            "id": firm.id,
            "name": firm.name,
            "location": firm.location,
            "website": firm.website,
            "practice_areas": firm.practice_areas or [],
            "description": firm.description,
            "contact_info": firm.contact_info or {},
            "created_at": firm.created_at.isoformat() if firm.created_at else None,
            "updated_at": firm.updated_at.isoformat() if firm.updated_at else None
        }

    async def list_firms(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """List all firms with pagination"""

        firms = self.db.query(Firm).offset(skip).limit(limit).all()

        return [
            {
                "id": firm.id,
                "name": firm.name,
                "location": firm.location,
                "website": firm.website,
                "practice_areas": firm.practice_areas or [],
                "description": firm.description,
                "contact_info": firm.contact_info or {},
                "created_at": firm.created_at.isoformat() if firm.created_at else None,
                "updated_at": firm.updated_at.isoformat() if firm.updated_at else None
            }
            for firm in firms
        ]

    async def update_firm(self, firm_id: int, firm_data: Dict[str, Any]) -> Optional[Firm]:
        """Update firm data"""

        firm = self.db.query(Firm).filter(Firm.id == firm_id).first()

        if not firm:
            return None

        # Update fields if provided
        if "name" in firm_data:
            firm.name = firm_data["name"]
        if "location" in firm_data:
            firm.location = firm_data["location"]
        if "website" in firm_data:
            firm.website = firm_data["website"]
        if "practice_areas" in firm_data:
            firm.practice_areas = firm_data["practice_areas"]
        if "description" in firm_data:
            firm.description = firm_data["description"]
        if "contact_info" in firm_data:
            firm.contact_info = firm_data["contact_info"]

        firm.updated_at = datetime.utcnow()

        self.db.commit()
        self.db.refresh(firm)

        return firm

    async def delete_firm(self, firm_id: int) -> bool:
        """Delete a firm"""

        firm = self.db.query(Firm).filter(Firm.id == firm_id).first()

        if not firm:
            return False

        self.db.delete(firm)
        self.db.commit()

        return True

    async def search_firms(
        self,
        query: str,
        location: Optional[str] = None,
        practice_areas: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Search firms by name, location, or practice areas"""

        query_obj = self.db.query(Firm)

        # Filter by name (case-insensitive)
        if query:
            query_obj = query_obj.filter(Firm.name.ilike(f"%{query}%"))

        # Filter by location
        if location:
            query_obj = query_obj.filter(Firm.location.ilike(f"%{location}%"))

        # Filter by practice areas
        if practice_areas:
            for area in practice_areas:
                query_obj = query_obj.filter(Firm.practice_areas.contains([area]))

        firms = query_obj.all()

        return [
            {
                "id": firm.id,
                "name": firm.name,
                "location": firm.location,
                "website": firm.website,
                "practice_areas": firm.practice_areas or [],
                "description": firm.description,
                "contact_info": firm.contact_info or {},
                "created_at": firm.created_at.isoformat() if firm.created_at else None,
                "updated_at": firm.updated_at.isoformat() if firm.updated_at else None
            }
            for firm in firms
        ]

    async def get_firm_statistics(self, firm_id: int) -> Dict[str, Any]:
        """Get statistics for a firm"""

        firm = self.db.query(Firm).filter(Firm.id == firm_id).first()

        if not firm:
            return {}

        # Count related analyses
        competitor_analyses_count = len(firm.competitor_analyses)
        ranking_analyses_count = len(firm.ranking_analyses)
        website_analyses_count = len(firm.website_analyses)
        recommendations_count = len(firm.recommendations)

        # Get most recent analysis dates
        latest_competitor_analysis = None
        latest_ranking_analysis = None
        latest_website_analysis = None

        if firm.competitor_analyses:
            latest_competitor_analysis = max(
                analysis.created_at for analysis in firm.competitor_analyses
            ).isoformat()

        if firm.ranking_analyses:
            latest_ranking_analysis = max(
                analysis.created_at for analysis in firm.ranking_analyses
            ).isoformat()

        if firm.website_analyses:
            latest_website_analysis = max(
                analysis.created_at for analysis in firm.website_analyses
            ).isoformat()

        return {
            "firm_id": firm_id,
            "total_competitor_analyses": competitor_analyses_count,
            "total_ranking_analyses": ranking_analyses_count,
            "total_website_analyses": website_analyses_count,
            "total_recommendations": recommendations_count,
            "latest_competitor_analysis": latest_competitor_analysis,
            "latest_ranking_analysis": latest_ranking_analysis,
            "latest_website_analysis": latest_website_analysis,
            "firm_created": firm.created_at.isoformat() if firm.created_at else None
        }