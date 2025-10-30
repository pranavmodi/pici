from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from backend.app.core.database import Base


class CompetitorAnalysis(Base):
    __tablename__ = "competitor_analyses"

    id = Column(Integer, primary_key=True, index=True)
    firm_id = Column(Integer, ForeignKey("firms.id"), nullable=False)
    analysis_type = Column(String(50), default="geographic_practice")  # Type of competitor analysis
    status = Column(String(20), default="pending")  # pending, in_progress, completed, failed

    # Analysis parameters
    search_radius_miles = Column(Integer, default=50)
    practice_areas_filter = Column(JSON)  # List of practice areas to focus on

    # Results summary
    competitors_found = Column(Integer, default=0)
    analysis_summary = Column(Text)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)

    # Relationships
    firm = relationship("Firm", back_populates="competitor_analyses")
    competitors = relationship("Competitor", back_populates="analysis")


class Competitor(Base):
    __tablename__ = "competitors"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("competitor_analyses.id"), nullable=False)

    # Competitor firm details
    name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False)
    website = Column(String(500))
    practice_areas = Column(JSON)  # List of practice areas
    description = Column(Text)

    # Analysis metrics
    similarity_score = Column(Float)  # 0-100 similarity to the original firm
    geographic_distance_miles = Column(Float)
    practice_area_overlap = Column(Float)  # 0-1 percentage of overlapping practice areas
    chatgpt_ranking_score = Column(Float)  # 0-100 based on ChatGPT analysis

    # Additional data
    contact_info = Column(JSON)
    social_media = Column(JSON)
    reviews_rating = Column(Float)
    reviews_count = Column(Integer)

    # Source information
    data_source = Column(String(100))  # Where the data was found
    search_query = Column(String(500))  # The search query that found this competitor

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    analysis = relationship("CompetitorAnalysis", back_populates="competitors")