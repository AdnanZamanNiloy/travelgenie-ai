# TravelGenie – AI-Powered Intelligent Travel Planner

<p align="center">
  <strong>AI-Powered Travel Planning Agent System</strong><br>
  <em>Built for the Kaggle "AI Agents: Intensive Vibe Coding Capstone Project with Google"</em>
</p>

---

## Overview

TravelGenie is a production-quality AI Concierge Travel Agent that uses a **multi-agent system** powered by Google ADK, **MCP server** integration, and professional **security features** to create personalized travel itineraries.

The system demonstrates:
- **Agent / Multi-Agent System** – 5 specialized AI agents working together
- **MCP Server** – Real tool integration via Model Context Protocol
- **Security** – Input validation, prompt injection detection, rate limiting

## Architecture

```mermaid
graph TB
    subgraph "Frontend"
        UI[Streamlit UI]
    end

    subgraph "Backend API"
        API[FastAPI Server]
        SEC[Security Middleware]
    end

    subgraph "Multi-Agent System"
        PA[Planner Agent]
        IA[Itinerary Agent]
        BA[Budget Agent]
        WA[Weather Agent]
        RA[Recommendation Agent]
    end

    subgraph "MCP Server"
        MCP[MCP Server]
    end

    subgraph "External APIs"
        GEM[Google Gemini]
        OSM[OpenStreetMap]
        MET[Open-Meteo]
        ER[ExchangeRate API]
        RC[REST Countries]
    end

    UI -->|HTTP| API
    API --> SEC
    SEC --> PA
    PA --> IA
    PA --> BA
    PA --> WA
    PA --> RA
    IA --> MCP
    WA --> MCP
    RA --> MCP
    MCP --> OSM
    MCP --> MET
    MCP --> ER
    MCP --> RC
    IA --> GEM
    BA --> GEM
```

## Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI, Python 3.11 |
| Frontend | Streamlit |
| AI Agent | Google Gemini 2.0 Flash |
| MCP Server | FastMCP SDK |
| Data Models | Pydantic v2 |
| Weather | Open-Meteo API |
| Places | OpenStreetMap/Overpass API |
| Countries | REST Countries API |
| Currency | ExchangeRate API |
| PDF Export | ReportLab |
| Testing | Pytest |
| Container | Docker |

## Project Structure

```
voyageai/
├── backend/              # FastAPI backend
│   ├── main.py          # Application entry point
│   ├── security.py      # Security middleware
│   └── __init__.py
├── frontend/             # Streamlit frontend
│   └── app.py           # User interface
├── agents/               # Multi-agent system
│   ├── planner_agent.py # Orchestrator agent
│   ├── itinerary_agent.py
│   ├── budget_agent.py
│   ├── weather_agent.py
│   └── recommendation_agent.py
├── mcp_server/           # MCP server
│   └── server.py        # Tool implementations
├── tools/                # MCP client
│   └── mcp_client.py    # Tool access layer
├── services/             # Business logic
│   ├── gemini_service.py
│   ├── itinerary_service.py
│   └── export_service.py
├── models/               # Data models
│   └── travel.py        # Pydantic models
├── config/               # Configuration
│   └── settings.py      # App settings
├── tests/                # Unit tests
├── docs/                 # Documentation
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Quick Start

### Prerequisites
- Python 3.10+
- Google API Key (free tier)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/voyageai.git
cd voyageai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your Google API key
```

### Running the Application

```bash
# Start the backend
uvicorn backend.main:app --reload --port 8000

# In a separate terminal, start the frontend
streamlit run frontend/app.py --port 8501
```

Open http://localhost:8501 in your browser.

### Running with Docker

```bash
# Build and start all services
docker-compose up --build

# Access:
# Frontend: http://localhost:8501
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Agent Workflow

```mermaid
sequenceDiagram
    participant User
    participant API as FastAPI
    participant PA as Planner Agent
    participant WA as Weather Agent
    participant RA as Recommendation Agent
    participant IA as Itinerary Agent
    participant BA as Budget Agent
    participant MCP as MCP Server

    User->>API: POST /api/v1/plan-trip
    API->>API: Validate & Sanitize Input
    API->>PA: plan_trip(request)

    PA->>WA: execute(destination, days)
    WA->>MCP: get_weather(destination)
    MCP-->>WA: Weather forecasts
    WA-->>PA: Weather analysis

    PA->>RA: execute(destination, preferences)
    RA->>MCP: search_places()
    RA->>MCP: restaurant_lookup()
    RA->>MCP: hotel_lookup()
    RA->>MCP: get_local_tips()
    MCP-->>RA: Place data
    RA-->>PA: Recommendations

    PA->>IA: execute(request, weather, recommendations)
    IA->>IA: Generate itinerary with Gemini
    IA-->>PA: Day-by-day plan

    PA->>BA: execute(request, itinerary)
    BA->>BA: Calculate budget breakdown
    BA-->>PA: Budget allocation

    PA-->>API: Complete itinerary
    API-->>User: JSON response
```

## MCP Server Tools

| Tool | Description | API Source |
|------|-------------|------------|
| `search_places()` | Find attractions, museums, parks | OpenStreetMap Overpass |
| `get_weather()` | 16-day weather forecast | Open-Meteo |
| `currency_conversion()` | Real-time exchange rates | ExchangeRate API |
| `hotel_lookup()` | Hotel search by location | OpenStreetMap Overpass |
| `restaurant_lookup()` | Restaurant search | OpenStreetMap Overpass |
| `get_local_tips()` | Country info & cultural tips | REST Countries API |

## Security Features

| Feature | Implementation |
|---------|---------------|
| API Key Storage | `.env` file (never committed) |
| Input Validation | Pydantic + custom validators |
| Prompt Injection Detection | Pattern matching + keyword analysis |
| Rate Limiting | In-memory sliding window |
| CORS Protection | Configurable allowed origins |
| Error Handling | Sanitized error responses |
| Logging | Structured logging with structlog |

### Prompt Injection Protection

TravelGenie detects and blocks:
- Instruction override attempts
- System prompt extraction
- Role-playing jailbreaks
- Code injection attempts
- Suspicious keyword combinations

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/health` | GET | Health check |
| `/api/v1/plan-trip` | POST | Create itinerary |
| `/api/v1/trip/{trip_id}` | GET | Retrieve itinerary |
| `/api/v1/export/{trip_id}/{format}` | GET | Export PDF/MD/JSON |
| `/api/v1/validate` | GET | Validate input |
| `/docs` | GET | Swagger documentation |

## Export Features

- **PDF** – Professional formatted document with tables
- **Markdown** – Clean markdown for sharing
- **JSON** – Machine-readable structured data

## Deployment

### Render (Free)

1. Push to GitHub
2. Connect repository to Render
3. Add environment variables
4. Deploy as Docker service

### Railway (Free)

1. Install Railway CLI
2. Run `railway init`
3. Configure `railway.json`
4. Deploy with `railway up`

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=backend --cov=agents --cov=models

# Run specific test
pytest tests/test_security.py -v
```

## Screenshots

> The application features a modern dark theme with:
> - Gradient backgrounds and glass-morphism cards
> - Interactive form inputs
> - Animated loading states
> - Responsive layout
> - Budget dashboard with metrics
> - Day-by-day timeline itinerary
> - Packing checklist with checkboxes
> - Export buttons for all formats

## Video Demo Script

### 5-Minute Demo Outline

**0:00-0:30 – Problem Statement**
Travel planning is overwhelming. Users spend hours researching destinations, comparing prices, and creating itineraries.

**0:30-1:00 – Solution Overview**
TravelGenie is an AI-powered travel planner that creates personalized itineraries in seconds using a multi-agent system.

**1:00-2:00 – Architecture Demo**
Show the agent system: Planner, Itinerary, Budget, Weather, and Recommendation agents working together via MCP tools.

**2:00-3:30 – Live Demo**
Enter a destination (e.g., "Tokyo, Japan"), set budget and preferences, and watch the agents create a complete itinerary.

**3:30-4:15 – Technical Deep Dive**
Demonstrate the MCP server, security features, and real-time data fetching from free APIs.

**4:15-5:00 – Conclusion**
Show export features (PDF, Markdown, JSON) and summarize the technical implementation.

## Kaggle Writeup Summary

This project demonstrates:
1. **Multi-Agent System** – 5 specialized agents with a planner orchestrator
2. **MCP Integration** – 6 tools communicating through Model Context Protocol
3. **Professional Security** – Input validation, prompt injection protection, rate limiting

The system uses only free APIs and runs on a standard laptop, making it fully accessible for development and deployment.

## License

MIT License

## Acknowledgments

- Google Gemini API for AI capabilities
- OpenStreetMap for geographic data
- Open-Meteo for weather forecasts
- MCP Python SDK for tool integration
- FastAPI and Streamlit for the web framework
