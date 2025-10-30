import asyncio
from typing import List, Dict, Any, Optional
from openai import OpenAI
from pydantic import BaseModel

from backend.app.core.config import settings


class CompetitorAnalysisResult(BaseModel):
    firm_name: str
    location: str
    practice_areas: List[str]
    similarity_score: float
    reasoning: str
    website: Optional[str] = None
    estimated_cases_per_year: Optional[int] = None


class RankingAnalysisResult(BaseModel):
    query: str
    firm_ranking: int
    competitor_rankings: List[Dict[str, Any]]
    analysis: str
    improvement_suggestions: List[str]


class WebsiteAnalysisResult(BaseModel):
    seo_score: float
    content_quality_score: float
    technical_score: float
    improvement_areas: List[str]
    competitive_advantages: List[str]
    specific_recommendations: List[str]


class RecommendationResult(BaseModel):
    recommendation_type: str
    priority: str  # high, medium, low
    title: str
    description: str
    expected_impact: str
    implementation_steps: List[str]


class OpenAIService:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
        self.max_tokens = settings.OPENAI_MAX_OUTPUT_TOKENS

    async def find_competitors(
        self,
        firm_name: str,
        location: str,
        practice_areas: List[str],
        search_results: List[Dict[str, Any]]
    ) -> List[CompetitorAnalysisResult]:
        """Analyze search results to identify relevant competitors"""

        prompt = f"""
        You are a legal industry expert analyzing competitors for a Personal Injury law firm.

        Target Firm:
        - Name: {firm_name}
        - Location: {location}
        - Practice Areas: {', '.join(practice_areas)}

        Search Results to analyze:
        {search_results}

        Identify the top 5 most relevant competitors from these search results. For each competitor, provide:
        1. Why they are a strong competitor (geographic proximity, practice area overlap, similar target market)
        2. Similarity score (0-100) based on location proximity and practice area overlap
        3. Estimated competitive threat level

        Focus on firms that:
        - Are in the same geographic market or nearby areas
        - Handle similar types of personal injury cases
        - Target similar client demographics
        - Have similar firm size/scope

        Exclude:
        - Referral services or directories
        - Non-law firms
        - Firms outside reasonable geographic competition
        """

        try:
            response = await asyncio.to_thread(
                self.client.responses.parse,
                model=self.model,
                input=[
                    {"role": "system", "content": "You are a legal industry expert specializing in competitive analysis for Personal Injury law firms."},
                    {"role": "user", "content": prompt}
                ],
                text_format=List[CompetitorAnalysisResult],
                max_output_tokens=self.max_tokens
            )

            return response.output_parsed
        except Exception as e:
            print(f"Error in competitor analysis: {e}")
            return []

    async def analyze_chatgpt_rankings(
        self,
        firm_name: str,
        competitors: List[str],
        search_queries: List[str]
    ) -> List[RankingAnalysisResult]:
        """Analyze how firms rank in ChatGPT responses to legal queries"""

        results = []

        for query in search_queries:
            prompt = f"""
            You are analyzing how different Personal Injury law firms would be recommended by ChatGPT for this query:

            Query: "{query}"

            Firms to analyze:
            - Target firm: {firm_name}
            - Competitors: {', '.join(competitors)}

            Simulate how ChatGPT would rank these firms if asked to recommend Personal Injury lawyers for this query. Consider:
            1. Reputation and online presence
            2. Specialization in relevant practice areas
            3. Geographic relevance
            4. Client reviews and testimonials
            5. Professional achievements

            Provide:
            1. Ranking of all firms (1 = most likely to be recommended first)
            2. Reasoning for each firm's position
            3. What the target firm could do to improve its ranking
            """

            try:
                response = await asyncio.to_thread(
                    self.client.responses.parse,
                    model=self.model,
                    input=[
                        {"role": "system", "content": "You are a legal industry expert analyzing competitive positioning."},
                        {"role": "user", "content": prompt}
                    ],
                    text_format=RankingAnalysisResult,
                    max_output_tokens=self.max_tokens
                )

                results.append(response.output_parsed)
            except Exception as e:
                print(f"Error in ranking analysis for query '{query}': {e}")

        return results

    async def analyze_website(
        self,
        website_url: str,
        website_content: str,
        competitor_websites: List[Dict[str, Any]]
    ) -> WebsiteAnalysisResult:
        """Analyze a firm's website for SEO and competitive positioning"""

        prompt = f"""
        Analyze this Personal Injury law firm website for SEO effectiveness and competitive positioning.

        Website URL: {website_url}

        Website Content: {website_content[:5000]}  # Truncated for analysis

        Competitor Websites Data: {competitor_websites}

        Provide analysis on:

        1. SEO Score (0-100) based on:
           - Title tags and meta descriptions
           - Header structure (H1, H2, etc.)
           - Content quality and keyword usage
           - Internal linking structure
           - Mobile-friendliness indicators

        2. Content Quality Score (0-100) based on:
           - Relevance to Personal Injury practice
           - Client-focused messaging
           - Clear calls-to-action
           - Trust signals and credentials
           - Case results and testimonials

        3. Technical Score (0-100) based on:
           - Page load speed indicators
           - Mobile responsiveness
           - Site structure and navigation
           - Contact information accessibility

        4. Competitive Advantages and Weaknesses compared to competitors

        5. Specific, actionable recommendations for improvement
        """

        try:
            response = await asyncio.to_thread(
                self.client.responses.parse,
                model=self.model,
                input=[
                    {"role": "system", "content": "You are a digital marketing expert specializing in law firm websites and SEO."},
                    {"role": "user", "content": prompt}
                ],
                text_format=WebsiteAnalysisResult,
                max_output_tokens=self.max_tokens
            )

            return response.output_parsed
        except Exception as e:
            print(f"Error in website analysis: {e}")
            raise

    async def generate_recommendations(
        self,
        firm_data: Dict[str, Any],
        competitor_analysis: Dict[str, Any],
        ranking_analysis: Optional[Dict[str, Any]] = None,
        website_analysis: Optional[Dict[str, Any]] = None
    ) -> List[RecommendationResult]:
        """Generate comprehensive recommendations based on all analyses"""

        prompt = f"""
        Generate strategic recommendations for this Personal Injury law firm based on comprehensive competitive analysis.

        Firm Data: {firm_data}

        Competitor Analysis Results: {competitor_analysis}

        ChatGPT Ranking Analysis: {ranking_analysis or 'Not available'}

        Website Analysis: {website_analysis or 'Not available'}

        Provide 5-8 strategic recommendations covering:

        1. Competitive Positioning
           - How to differentiate from competitors
           - Underserved market opportunities
           - Unique value propositions to develop

        2. Digital Marketing & SEO
           - Website improvements for better search rankings
           - Content marketing strategies
           - Local SEO optimizations

        3. Practice Development
           - Practice areas to emphasize or add
           - Geographic expansion opportunities
           - Referral relationship strategies

        4. Online Presence
           - Social media strategy
           - Review management
           - Thought leadership content

        For each recommendation, provide:
        - Clear priority level (high/medium/low)
        - Expected impact on competitive position
        - Specific implementation steps
        - Timeline for execution

        Focus on actionable, specific recommendations that will improve the firm's competitive position.
        """

        try:
            response = await asyncio.to_thread(
                self.client.responses.parse,
                model=self.model,
                input=[
                    {"role": "system", "content": "You are a legal industry consultant specializing in Personal Injury firm strategy and competitive positioning."},
                    {"role": "user", "content": prompt}
                ],
                text_format=List[RecommendationResult],
                max_output_tokens=self.max_tokens
            )

            return response.output_parsed
        except Exception as e:
            print(f"Error generating recommendations: {e}")
            return []

    async def compare_firms(
        self,
        firm1_data: Dict[str, Any],
        firm2_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compare two firms and provide detailed analysis"""

        prompt = f"""
        Compare these two Personal Injury law firms across multiple dimensions:

        Firm 1: {firm1_data}
        Firm 2: {firm2_data}

        Provide comparative analysis on:
        1. Practice area strengths and weaknesses
        2. Geographic market coverage
        3. Online presence and marketing effectiveness
        4. Competitive advantages and disadvantages
        5. Recommendations for Firm 1 to compete more effectively

        Be specific and actionable in your recommendations.
        """

        try:
            response = await asyncio.to_thread(
                self.client.responses.create,
                model=self.model,
                input=[
                    {"role": "system", "content": "You are a legal industry expert providing competitive analysis."},
                    {"role": "user", "content": prompt}
                ],
                max_output_tokens=self.max_tokens
            )

            return {"comparison": response.output_text}
        except Exception as e:
            print(f"Error in firm comparison: {e}")
            return {"comparison": "Error performing comparison"}