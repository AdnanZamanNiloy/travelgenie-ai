# TravelGenie – AI-Powered Intelligent Travel Planner

## Kaggle Writeup: AI Agents Capstone Project

---

### Problem Statement

Travel planning is a complex, time-consuming process that requires researching destinations, comparing prices, checking weather, finding restaurants, and creating cohesive itineraries. Most travelers spend 10-20 hours planning a single trip, often missing hidden gems and optimizing poorly for their budget.

### Motivation

The goal was to build an AI agent system that eliminates the manual effort of travel planning while demonstrating advanced AI engineering concepts: multi-agent coordination, tool integration via MCP, and production-grade security.

TravelGenie was designed to look and function like a real startup product—not a university assignment.

### Architecture

The system uses a **hierarchical multi-agent architecture** with 5 specialized agents:

**Planner Agent (Orchestrator)**
- Receives the user's travel request
- Determines which agents to activate
- Coordinates execution order
- Assembles the final itinerary

**Itinerary Agent**
- Creates day-by-day schedules
- Integrates weather and place data
- Balances activities with rest time

**Budget Agent**
- Allocates budget across categories
- Ensures spending stays within limits
- Provides per-person breakdowns

**Weather Agent**
- Fetches real-time weather forecasts
- Suggests weather-appropriate activities
- Recommends packing items

**Recommendation Agent**
- Finds attractions, restaurants, and hotels
- Matches recommendations to preferences
- Provides cultural tips and local advice

### MCP Server Implementation

The MCP (Model Context Protocol) server exposes 6 tools that agents can call:

| Tool | Data Source | Purpose |
|------|------------|---------|
| `search_places()` | OpenStreetMap Overpass API | Find attractions |
| `get_weather()` | Open-Meteo API | Weather forecasts |
| `currency_conversion()` | ExchangeRate API | Price conversion |
| `hotel_lookup()` | OpenStreetMap | Accommodation |
| `restaurant_lookup()` | OpenStreetMap | Dining options |
| `get_local_tips()` | REST Countries API | Cultural information |

All tools use async HTTP clients for non-blocking execution. The MCP server communicates with agents through the FastMCP SDK's standard protocol.

### Security Implementation

**Input Validation**
- Pydantic models enforce type safety
- Custom validators check range constraints
- Destination names are sanitized

**Prompt Injection Detection**
- Pattern matching against 20+ known attack vectors
- Suspicious keyword detection
- Risk scoring system (none/low/medium/high)

**Rate Limiting**
- Sliding window algorithm
- Per-client tracking
- Configurable limits

**Error Handling**
- Sanitized error messages
- Structured logging
- No secret exposure

### Agent Design

Each agent follows a consistent pattern:

1. **Execute** – Main entry point
2. **Build Context** – Gather required data
3. **Process** – Use Gemini for reasoning
4. **Parse** – Extract structured data
5. **Fallback** – Handle failures gracefully

The Planner Agent uses sequential execution to ensure data dependencies are met (weather before itinerary, itinerary before budget).

### Challenges

1. **Gemini JSON Parsing** – Gemini sometimes returns malformed JSON. Solved with regex extraction and fallback generation.

2. **API Rate Limits** – OpenStreetMap Overpass API has usage limits. Implemented error handling and graceful degradation.

3. **Cross-Agent Data Flow** – Ensuring weather data flows to the itinerary agent required careful context passing.

4. **PDF Generation** – Creating professional PDFs from itinerary data required ReportLab template design.

### Results

- Complete itinerary generated in 15-30 seconds
- 5 specialized agents coordinating seamlessly
- 6 MCP tools providing real-world data
- Professional PDF/Markdown/JSON exports
- Full test coverage for security features

### Future Improvements

1. **Real-time Booking Integration** – Connect to hotel/flight APIs
2. **User Memory** – Remember past trips and preferences
3. **Multi-language Support** – Itineraries in multiple languages
4. **Collaborative Planning** – Share and edit plans with travel companions
5. **Offline Mode** – Cache data for areas without connectivity

---

*Built with Google Gemini, FastMCP, FastAPI, and Streamlit.*
