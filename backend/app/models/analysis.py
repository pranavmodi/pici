from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from backend.app.core.database import Base


class RankingAnalysis(Base):
    __tablename__ = "ranking_analyses"

    id = Column(Integer, primary_key=True, index=True)
    firm_id = Column(Integer, ForeignKey("firms.id"), nullable=False)

    # Analysis parameters
    search_queries = Column(JSON)  # List of search queries tested
    chatgpt_model = Column(String(50), default="gpt-5")
    analysis_type = Column(String(50), default="competitive_ranking")

    # Results
    rankings = Column(JSON)  # Detailed ranking results for each query
    overall_score = Column(Float)  # Overall ranking score 0-100
    competitor_rankings = Column(JSON)  # How competitors ranked for same queries

    # Analysis insights
    insights = Column(JSON)  # Key insights from the analysis
    recommendations = Column(JSON)  # Improvement recommendations

    # Status
    status = Column(String(20), default="pending")  # pending, in_progress, completed, failed

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)

    # Relationships
    firm = relationship("Firm", back_populates="ranking_analyses")


class WebsiteAnalysis(Base):
    __tablename__ = "website_analyses"

    id = Column(Integer, primary_key=True, index=True)
    firm_id = Column(Integer, ForeignKey("firms.id"), nullable=False)

    # Website details
    website_url = Column(String(500), nullable=False)

    # SEO Analysis
    seo_score = Column(Float)  # Overall SEO score 0-100
    page_speed_score = Column(Float)  # Page speed score
    mobile_friendly_score = Column(Float)  # Mobile friendliness score

    # Content Analysis
    content_analysis = Column(JSON)  # Analysis of website content
    keyword_analysis = Column(JSON)  # Keywords found and analysis
    content_gaps = Column(JSON)  # Missing content areas

    # Technical Analysis
    technical_issues = Column(JSON)  # Technical SEO issues found
    meta_analysis = Column(JSON)  # Meta tags, descriptions, etc.
    schema_analysis = Column(JSON)  # Schema markup analysis

    # Competitive Analysis
    competitor_comparison = Column(JSON)  # How it compares to competitors

    # Recommendations
    improvements = Column(JSON)  # Specific improvement recommendations
    priority_actions = Column(JSON)  # High-priority actions to take

    # Status
    status = Column(String(20), default="pending")  # pending, in_progress, completed, failed

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)

    # Relationships
    firm = relationship("Firm", back_populates="website_analyses")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    firm_id = Column(Integer, ForeignKey("firms.id"), nullable=False)

    # Recommendation details
    recommendation_type = Column(String(50), nullable=False)  # competitor, seo, content, etc.
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)

    # Recommendation data
    recommendations = Column(JSON)  # Detailed recommendations
    reasoning = Column(JSON)  # AI reasoning behind recommendations
    priority_score = Column(Float)  # 0-100 priority score
    estimated_impact = Column(String(20))  # low, medium, high
    implementation_difficulty = Column(String(20))  # easy, medium, hard

    # Associated data
    source_analysis_id = Column(Integer)  # ID of the analysis this came from
    source_analysis_type = Column(String(50))  # Type of analysis

    # Status
    status = Column(String(20), default="active")  # active, implemented, dismissed

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    firm = relationship("Firm", back_populates="recommendations")