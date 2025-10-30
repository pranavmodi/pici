from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from backend.app.core.database import Base


class Firm(Base):
    __tablename__ = "firms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    location = Column(String(255), nullable=False, index=True)
    website = Column(String(500))
    practice_areas = Column(JSON)  # List of practice areas
    description = Column(Text)
    contact_info = Column(JSON)  # Email, phone, etc.

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    competitor_analyses = relationship("CompetitorAnalysis", back_populates="firm")
    ranking_analyses = relationship("RankingAnalysis", back_populates="firm")
    website_analyses = relationship("WebsiteAnalysis", back_populates="firm")
    recommendations = relationship("Recommendation", back_populates="firm")