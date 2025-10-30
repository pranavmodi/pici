# PICI - PI Firm Competition Intelligence

A web application that analyzes competition for Personal Injury law firms using AI-powered insights.

## Features

- **Competitor Discovery**: Find similar PI firms by geographic location and practice areas
- **ChatGPT Ranking Analysis**: Analyze how firms rank in AI-powered search recommendations
- **Website SEO Analysis**: Comprehensive analysis of firm websites with improvement suggestions
- **AI Recommendations**: Strategic recommendations based on competitive analysis
- **Competition Intelligence Dashboard**: Comprehensive analytics and insights

## Tech Stack

- **Backend**: FastAPI (Python 3.11)
- **Frontend**: Vanilla JavaScript with Tailwind CSS
- **Database**: PostgreSQL with SQLAlchemy ORM
- **AI**: OpenAI Responses API (GPT-5)
- **Search**: SerpAPI/Google Custom Search API
- **Web Scraping**: BeautifulSoup4

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL
- Node.js (for frontend development)
- OpenAI API key
- SerpAPI key (optional but recommended)

### Installation

1. **Navigate to project directory**
   ```bash
   cd /home/ubuntu/pici
   ```

2. **Create and activate virtual environment**
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup environment variables**
   ```bash
   # Edit .env with your API keys and database credentials
   # The .env file is already created with Neon database configuration
   ```

5. **Setup Database**
   ```bash
   # Create the database (if it doesn't exist)
   python scripts/create_database.py

   # Run migrations to create tables
   python -m alembic upgrade head

   # Test database connection
   python scripts/test_database.py
   ```

6. **Install frontend dependencies**
   ```bash
   cd frontend
   npm install
   ```

### Running the Application

1. **Start the backend server**
   ```bash
   # From project root
   source venv/bin/activate
   python scripts/start_server.py

   # Or manually with uvicorn:
   # uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Start the frontend development server**
   ```bash
   cd frontend
   npm run dev
   # Or serve static files
   npm run serve
   ```

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Configuration

### Required Environment Variables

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
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_DB=pici_db

# Application
HOST=0.0.0.0
PORT=8000
DEBUG=True
SECRET_KEY=your_secret_key_here
```

## Project Structure

```
/home/ubuntu/pici/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/v1/         # API endpoints
│   │   │   └── endpoints/  # Route handlers
│   │   ├── core/           # Configuration & database
│   │   ├── models/         # SQLAlchemy database models
│   │   └── services/       # Business logic & AI integration
│   └── alembic/            # Database migrations
├── frontend/               # Vanilla JS + Tailwind CSS
│   ├── src/
│   │   ├── pages/          # Application pages
│   │   ├── utils/          # Utility functions
│   │   └── styles/         # CSS styles
│   └── static/             # Static assets
├── scripts/                # Utility scripts
│   ├── create_database.py  # Database creation
│   ├── test_database.py    # Database testing
│   └── start_server.py     # Server startup
├── requirements.txt        # Python dependencies
├── alembic.ini            # Alembic configuration
├── .env                   # Environment variables
├── .gitignore
├── CLAUDE.md              # Claude Code documentation
└── README.md              # This file
```

## API Usage

### Key Endpoints

- `POST /api/v1/firms/` - Create a new firm
- `GET /api/v1/firms/{firm_id}` - Get firm details
- `POST /api/v1/competitors/analyze` - Analyze competitors
- `POST /api/v1/analysis/rankings` - Analyze ChatGPT rankings
- `POST /api/v1/analysis/website` - Analyze website SEO
- `POST /api/v1/recommendations/` - Generate recommendations

### Example Usage

```python
import httpx

# Create a firm
firm_data = {
    "name": "Smith & Associates",
    "location": "Miami, FL",
    "website": "https://smithlaw.com",
    "practice_areas": ["personal injury", "car accidents", "slip and fall"]
}

response = httpx.post("http://localhost:8000/api/v1/firms/", json=firm_data)
firm_id = response.json()["firm_id"]

# Analyze competitors
response = httpx.post(
    "http://localhost:8000/api/v1/competitors/analyze",
    json={"firm_id": firm_id}
)
```

## Database Schema

### Key Tables

- **firms**: Law firm information
- **competitor_analyses**: Competitor analysis sessions
- **competitors**: Individual competitor data
- **ranking_analyses**: ChatGPT ranking analysis results
- **website_analyses**: Website SEO analysis results
- **recommendations**: AI-generated recommendations

## Development

### Adding New Features

1. **Backend**: Add new endpoints in `backend/app/api/v1/endpoints/`
2. **Services**: Implement business logic in `backend/app/services/`
3. **Models**: Add database models in `backend/app/models/`
4. **Frontend**: Add new pages in `frontend/src/pages/`

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Downgrade (if needed)
alembic downgrade -1
```

### Testing

```bash
# Run backend tests
pytest backend/tests/

# Test API endpoints
curl -X GET http://localhost:8000/health
```

## OpenAI Responses API

This project uses the OpenAI Responses API (not Chat Completions) for structured AI analysis:

```python
from openai import OpenAI
from pydantic import BaseModel

class CompetitorAnalysis(BaseModel):
    firm_name: str
    similarity_score: float
    reasoning: str

client = OpenAI(api_key="your-key")
response = client.responses.parse(
    model="gpt-5",
    input=[
        {"role": "system", "content": "You are a legal industry expert."},
        {"role": "user", "content": "Analyze these competitors..."}
    ],
    text_format=CompetitorAnalysis,
    max_output_tokens=4000
)

result = response.output_parsed  # Pydantic object
```

## Deployment

### Production Setup

1. **Environment**: Set `DEBUG=False` in production
2. **Database**: Use production PostgreSQL instance
3. **Security**: Generate secure `SECRET_KEY`
4. **API Keys**: Set up production API keys with proper rate limits
5. **CORS**: Configure appropriate CORS origins

### Docker (Optional)

```dockerfile
# Example Dockerfile structure
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure you're in the project root and virtual environment is activated
2. **Database Connection**: Check PostgreSQL is running and credentials are correct
3. **API Rate Limits**: Monitor OpenAI and search API usage
4. **CORS Issues**: Check CORS configuration in `backend/app/main.py`

### Logs

- Application logs: Check console output
- Database logs: Check PostgreSQL logs
- API errors: Check FastAPI automatic error responses

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes following the code style
4. Add tests for new functionality
5. Submit a pull request

## License

This project is private and proprietary.