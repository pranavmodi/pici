# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**PICI** (Personal Injury Competition Intelligence) is a web application that analyzes competition for Personal Injury law firms. It uses AI to find similar firms, analyze their ChatGPT rankings, and provide recommendations for competitive improvements.

## Key Features

- **Competitor Discovery**: Uses OpenAI and search APIs to find similar PI firms by geographic location and case types
- **ChatGPT Ranking Analysis**: Analyzes how firms rank in ChatGPT searches and provides comparative insights
- **AI-Powered Recommendations**: Uses OpenAI Responses API to recommend between competitors with detailed reasoning
- **Website Analysis**: Provides SEO insights and improvement suggestions for firm websites
- **Competition Intelligence**: Comprehensive analysis dashboard for competitive positioning

## Tech Stack

- **Backend**: FastAPI (Python 3.11)
- **Frontend**: JavaScript with Tailwind CSS
- **Database**: PostgreSQL
- **AI**: OpenAI Responses API (GPT-5)
- **Search**: SerpAPI/Google Custom Search API
- **Web Scraping**: BeautifulSoup4

## OpenAI Integration Guidelines

**CRITICAL**: This project uses the **OpenAI Responses API** exclusively, never Chat Completions API.

### Responses API Usage:
```python
# Basic usage
response = client.responses.create(
    model="gpt-5",
    input="System: You are a legal industry expert.\n\nUser: Analyze this PI firm",
    max_output_tokens=4000
)
result = response.output_text

# Structured parsing with Pydantic
from pydantic import BaseModel

class CompetitorAnalysis(BaseModel):
    firm_name: str
    practice_areas: list[str]
    geographic_focus: str
    competitive_score: float
    recommendations: list[str]

response = client.responses.parse(
    model="gpt-5",
    input=[
        {"role": "system", "content": "Analyze PI firm competitors"},
        {"role": "user", "content": firm_data}
    ],
    text_format=CompetitorAnalysis,
    max_output_tokens=4000
)
analysis = response.output_parsed  # Pydantic object
```

## Development Commands

```bash
# Backend setup
cd /home/ubuntu/pici/pici
source venv/bin/activate
pip install -r requirements.txt

# Database setup
alembic upgrade head

# Run development server
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

# Run tests
pytest backend/tests/

# Frontend development
cd frontend
npm install
npm run dev

# Build frontend
npm run build
```

## Environment Configuration

Configure these essential environment variables in `.env`:

```bash
# OpenAI Configuration (Responses API)
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-5
OPENAI_MAX_OUTPUT_TOKENS=4000

# Search APIs
SERPAPI_API_KEY=your_serpapi_key_here
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_CSE_ID=your_google_cse_id_here

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/pici_db

# Application
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

## Project Structure

```
/home/ubuntu/pici/pici/
├── backend/
│   ├── app/
│   │   ├── api/          # API route handlers
│   │   ├── core/         # Configuration and database
│   │   ├── models/       # Database models
│   │   └── services/     # Business logic and AI integration
│   ├── alembic/          # Database migrations
│   └── tests/           # Backend tests
├── frontend/
│   ├── src/
│   │   ├── components/   # React-like components
│   │   ├── pages/        # Application pages
│   │   └── utils/        # Utility functions
│   └── static/          # Static assets
├── docs/                # Documentation
├── requirements.txt     # Python dependencies
├── .env                # Environment variables
└── CLAUDE.md           # This file
```

## Key Components

### Backend Services
- `backend/app/services/competitor_service.py` - Competitor discovery logic
- `backend/app/services/openai_service.py` - OpenAI Responses API integration
- `backend/app/services/search_service.py` - Search API integration
- `backend/app/services/analysis_service.py` - ChatGPT ranking analysis

### Database Models
- `backend/app/models/firm.py` - PI firm data model
- `backend/app/models/competitor.py` - Competitor analysis results
- `backend/app/models/analysis.py` - Ranking and recommendation data

### API Endpoints
- `/api/v1/firms/` - Firm management
- `/api/v1/competitors/analyze` - Competitor discovery
- `/api/v1/analysis/rankings` - ChatGPT ranking analysis
- `/api/v1/recommendations/` - AI-powered recommendations

## Development Guidelines

### Code Style
- Use functional, declarative programming
- Follow FastAPI best practices for async operations
- Use Pydantic models for data validation
- Implement proper error handling for API calls
- Use type hints throughout

### AI Integration Best Practices
- Always use structured parsing with Pydantic for complex analyses
- Implement retry logic for API failures
- Cache expensive AI operations
- Use appropriate prompt engineering for legal domain expertise
- Handle rate limiting gracefully

### Database Operations
- Use SQLAlchemy ORM for database operations
- Implement proper indexing for search performance
- Use database transactions for multi-step operations
- Follow database migration best practices with Alembic

### Testing Strategy
- Unit tests for service layer logic
- Integration tests for API endpoints
- Mock external API calls in tests
- Test error handling and edge cases

## Security Considerations

- Never log or expose API keys
- Validate all user inputs
- Implement rate limiting for API endpoints
- Use proper authentication for sensitive operations
- Sanitize data before AI processing

## Performance Optimization

- Cache competitor search results
- Implement database query optimization
- Use async operations for external API calls
- Consider background tasks for expensive operations
- Monitor API usage and costs

## Deployment Notes

- Configure production environment variables
- Set up proper logging and monitoring
- Implement health checks
- Use reverse proxy for production deployment
- Set up backup strategies for database and analysis results