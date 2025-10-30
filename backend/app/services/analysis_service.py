from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from datetime import datetime
import httpx
from bs4 import BeautifulSoup

from backend.app.models.firm import Firm
from backend.app.models.analysis import RankingAnalysis, WebsiteAnalysis
from backend.app.models.competitor import Competitor, CompetitorAnalysis
from backend.app.services.openai_service import OpenAIService


class AnalysisService:
    def __init__(self, db: Session):
        self.db = db
        self.openai_service = OpenAIService()

    async def analyze_chatgpt_rankings(
        self,
        firm_id: int,
        search_queries: List[str]
    ) -> RankingAnalysis:
        """Analyze ChatGPT rankings for firm and competitors"""

        # Get firm data
        firm = self.db.query(Firm).filter(Firm.id == firm_id).first()
        if not firm:
            raise ValueError(f"Firm with id {firm_id} not found")

        # Get recent competitors
        competitors = await self._get_recent_competitors(firm_id)

        # Create analysis record
        analysis = RankingAnalysis(
            firm_id=firm_id,
            search_queries=search_queries,
            chatgpt_model="gpt-5",
            status="in_progress"
        )
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)

        try:
            # Get competitor names for analysis
            competitor_names = [comp["name"] for comp in competitors]

            # Analyze rankings using OpenAI
            ranking_results = await self.openai_service.analyze_chatgpt_rankings(
                firm_name=firm.name,
                competitors=competitor_names,
                search_queries=search_queries
            )

            # Process results
            rankings_data = []
            competitor_rankings_data = []

            for result in ranking_results:
                rankings_data.append({
                    "query": result.query,
                    "firm_ranking": result.firm_ranking,
                    "analysis": result.analysis,
                    "improvement_suggestions": result.improvement_suggestions
                })

                competitor_rankings_data.extend(result.competitor_rankings)

            # Calculate overall score
            overall_score = self._calculate_overall_ranking_score(rankings_data)

            # Generate insights
            insights = await self._generate_ranking_insights(rankings_data, competitor_rankings_data)

            # Update analysis
            analysis.rankings = rankings_data
            analysis.overall_score = overall_score
            analysis.competitor_rankings = competitor_rankings_data
            analysis.insights = insights
            analysis.status = "completed"
            analysis.completed_at = datetime.utcnow()

            self.db.commit()

            return analysis

        except Exception as e:
            analysis.status = "failed"
            self.db.commit()
            raise

    async def analyze_website(
        self,
        firm_id: int,
        website_url: str
    ) -> WebsiteAnalysis:
        """Analyze a firm's website for SEO and competitive positioning"""

        # Get firm data
        firm = self.db.query(Firm).filter(Firm.id == firm_id).first()
        if not firm:
            raise ValueError(f"Firm with id {firm_id} not found")

        # Create analysis record
        analysis = WebsiteAnalysis(
            firm_id=firm_id,
            website_url=website_url,
            status="in_progress"
        )
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)

        try:
            # Scrape website content
            website_content = await self._scrape_website(website_url)

            # Get competitor websites for comparison
            competitor_websites = await self._get_competitor_websites(firm_id)

            # Analyze using OpenAI
            website_analysis_result = await self.openai_service.analyze_website(
                website_url=website_url,
                website_content=website_content,
                competitor_websites=competitor_websites
            )

            # Update analysis record
            analysis.seo_score = website_analysis_result.seo_score
            analysis.content_analysis = {
                "content_quality_score": website_analysis_result.content_quality_score,
                "improvement_areas": website_analysis_result.improvement_areas
            }
            analysis.technical_issues = []  # Would be populated by technical analysis
            analysis.competitor_comparison = {
                "competitive_advantages": website_analysis_result.competitive_advantages
            }
            analysis.improvements = website_analysis_result.specific_recommendations
            analysis.priority_actions = website_analysis_result.specific_recommendations[:3]  # Top 3
            analysis.status = "completed"
            analysis.completed_at = datetime.utcnow()

            self.db.commit()

            return analysis

        except Exception as e:
            analysis.status = "failed"
            self.db.commit()
            raise

    async def get_ranking_analysis(self, analysis_id: int) -> Optional[Dict[str, Any]]:
        """Get ranking analysis results"""

        analysis = self.db.query(RankingAnalysis).filter(
            RankingAnalysis.id == analysis_id
        ).first()

        if not analysis:
            return None

        return {
            "id": analysis.id,
            "firm_id": analysis.firm_id,
            "search_queries": analysis.search_queries,
            "chatgpt_model": analysis.chatgpt_model,
            "analysis_type": analysis.analysis_type,
            "rankings": analysis.rankings,
            "overall_score": analysis.overall_score,
            "competitor_rankings": analysis.competitor_rankings,
            "insights": analysis.insights,
            "recommendations": analysis.recommendations,
            "status": analysis.status,
            "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
            "completed_at": analysis.completed_at.isoformat() if analysis.completed_at else None
        }

    async def get_website_analysis(self, analysis_id: int) -> Optional[Dict[str, Any]]:
        """Get website analysis results"""

        analysis = self.db.query(WebsiteAnalysis).filter(
            WebsiteAnalysis.id == analysis_id
        ).first()

        if not analysis:
            return None

        return {
            "id": analysis.id,
            "firm_id": analysis.firm_id,
            "website_url": analysis.website_url,
            "seo_score": analysis.seo_score,
            "page_speed_score": analysis.page_speed_score,
            "mobile_friendly_score": analysis.mobile_friendly_score,
            "content_analysis": analysis.content_analysis,
            "keyword_analysis": analysis.keyword_analysis,
            "content_gaps": analysis.content_gaps,
            "technical_issues": analysis.technical_issues,
            "meta_analysis": analysis.meta_analysis,
            "schema_analysis": analysis.schema_analysis,
            "competitor_comparison": analysis.competitor_comparison,
            "improvements": analysis.improvements,
            "priority_actions": analysis.priority_actions,
            "status": analysis.status,
            "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
            "completed_at": analysis.completed_at.isoformat() if analysis.completed_at else None
        }

    async def _get_recent_competitors(self, firm_id: int) -> List[Dict[str, Any]]:
        """Get recent competitors for a firm"""

        # Get the most recent completed competitor analysis
        analysis = self.db.query(CompetitorAnalysis).filter(
            CompetitorAnalysis.firm_id == firm_id,
            CompetitorAnalysis.status == "completed"
        ).order_by(CompetitorAnalysis.completed_at.desc()).first()

        if not analysis:
            return []

        competitors = self.db.query(Competitor).filter(
            Competitor.analysis_id == analysis.id
        ).all()

        return [
            {
                "id": comp.id,
                "name": comp.name,
                "location": comp.location,
                "website": comp.website,
                "practice_areas": comp.practice_areas or []
            }
            for comp in competitors
        ]

    async def _scrape_website(self, url: str) -> str:
        """Scrape website content for analysis"""

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')

                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()

                # Get text content
                text = soup.get_text()

                # Clean up text
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = ' '.join(chunk for chunk in chunks if chunk)

                return text[:10000]  # Limit to first 10k characters

        except Exception as e:
            print(f"Error scraping website {url}: {e}")

        return ""

    async def _get_competitor_websites(self, firm_id: int) -> List[Dict[str, Any]]:
        """Get competitor website data for comparison"""

        competitors = await self._get_recent_competitors(firm_id)

        competitor_websites = []
        for comp in competitors:
            if comp["website"]:
                website_content = await self._scrape_website(comp["website"])
                competitor_websites.append({
                    "name": comp["name"],
                    "url": comp["website"],
                    "content": website_content[:2000]  # Limit content for comparison
                })

        return competitor_websites

    def _calculate_overall_ranking_score(self, rankings_data: List[Dict[str, Any]]) -> float:
        """Calculate overall ranking score from individual query results"""

        if not rankings_data:
            return 0.0

        total_score = 0.0
        for ranking in rankings_data:
            # Convert ranking position to score (1st = 100, 2nd = 90, etc.)
            position = ranking.get("firm_ranking", 10)
            if position <= 5:
                score = max(0, 110 - (position * 10))
            else:
                score = max(0, 60 - (position * 5))

            total_score += score

        return total_score / len(rankings_data)

    async def _generate_ranking_insights(
        self,
        rankings_data: List[Dict[str, Any]],
        competitor_rankings_data: List[Dict[str, Any]]
    ) -> List[str]:
        """Generate insights from ranking analysis"""

        insights = []

        # Analyze average ranking position
        avg_position = sum(r.get("firm_ranking", 10) for r in rankings_data) / len(rankings_data)

        if avg_position <= 2:
            insights.append("Your firm consistently ranks in the top 2 positions across search queries.")
        elif avg_position <= 5:
            insights.append("Your firm ranks in the top 5 for most queries but has room for improvement.")
        else:
            insights.append("Your firm's rankings need significant improvement to compete effectively.")

        # Analyze query performance variation
        rankings = [r.get("firm_ranking", 10) for r in rankings_data]
        if max(rankings) - min(rankings) > 3:
            insights.append("Your ranking performance varies significantly across different query types.")

        # Find best and worst performing queries
        best_query = min(rankings_data, key=lambda x: x.get("firm_ranking", 10))
        worst_query = max(rankings_data, key=lambda x: x.get("firm_ranking", 10))

        insights.append(f"Best performance: '{best_query['query']}' (Rank {best_query['firm_ranking']})")
        insights.append(f"Needs attention: '{worst_query['query']}' (Rank {worst_query['firm_ranking']})")

        return insights