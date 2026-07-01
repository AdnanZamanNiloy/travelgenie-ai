# TravelGenie Demo Script (5 minutes)

## Slide 1: Title (0:00 - 0:15)

**TravelGenie – AI-Powered Intelligent Travel Planner**

"Hi, I'm presenting TravelGenie, an AI-powered travel planner that creates personalized itineraries using a multi-agent system, MCP tool integration, and production-grade security."

---

## Slide 2: Problem (0:15 - 0:45)

**The Problem**

"Travel planning is overwhelming. The average trip requires 10-20 hours of research across multiple websites. Users struggle with:
- Information overload
- Budget optimization
- Weather-dependent planning
- Finding hidden gems
- Coordinating logistics"

---

## Slide 3: Solution (0:45 - 1:15)

**Our Solution**

"TravelGenie solves this with 5 AI agents working together:

1. **Planner Agent** – orchestrates everything
2. **Weather Agent** – real-time forecasts
3. **Recommendation Agent** – places and restaurants
4. **Itinerary Agent** – day-by-day planning
5. **Budget Agent** – smart money allocation

All powered by Google Gemini and connected through MCP tools."

---

## Slide 4: Architecture (1:15 - 2:00)

**System Architecture**

[Show architecture diagram]

"The system has 3 layers:

**Frontend** – Streamlit UI with modern dark theme
**Backend** – FastAPI with security middleware
**Agent Layer** – 5 specialized agents + MCP server

The MCP server exposes 6 tools: search_places, get_weather, currency_conversion, hotel_lookup, restaurant_lookup, and get_local_tips.

All data comes from free APIs: OpenStreetMap, Open-Meteo, ExchangeRate, and REST Countries."

---

## Slide 5: Live Demo (2:00 - 3:30)

**Live Demonstration**

1. **Open the application** at localhost:8501

2. **Enter trip details:**
   - Destination: "Tokyo, Japan"
   - Budget: $3000
   - Days: 7
   - Travelers: 2
   - Interests: Culture, Food, Sightseeing

3. **Click "Generate Itinerary"** and watch the agents work

4. **Show results:**
   - Weather forecast for Tokyo
   - 7-day itinerary with activities
   - Budget breakdown
   - Packing checklist
   - Emergency contacts
   - Local tips

5. **Export to PDF** and show the professional document

---

## Slide 6: Technical Deep Dive (3:30 - 4:15)

**Technical Implementation**

"The MCP server communicates with agents through a standard protocol:

```python
@mcp_server.tool()
async def search_places(destination: str, category: str):
    # OpenStreetMap Overpass API
    # Returns places with coordinates
```

Security features include:
- Prompt injection detection (20+ patterns)
- Rate limiting (sliding window)
- Input validation (Pydantic + custom)
- Structured logging

The system handles failures gracefully with fallback generation."

---

## Slide 7: Conclusion (4:15 - 5:00)

**Summary**

"TravelGenie demonstrates:

✅ **Multi-Agent System** – 5 specialized agents with a planner orchestrator
✅ **MCP Server** – 6 real tools communicating through Model Context Protocol
✅ **Security** – Prompt injection protection, rate limiting, input validation

The entire system uses only free APIs and runs on a standard laptop.

**Future work:** Real-time booking, user memory, multi-language support, and collaborative planning.

Thank you!"

---

## Technical Notes for Demo

### Before the Demo
1. Ensure `.env` has a valid `GOOGLE_API_KEY`
2. Start backend: `uvicorn backend.main:app --reload`
3. Start frontend: `streamlit run frontend/app.py`
4. Verify both services are running

### Backup Plan
If Gemini API is slow:
- Use a simpler destination (e.g., "Paris")
- Reduce days to 3
- Pre-generate a sample itinerary

### Key Talking Points
- All APIs are completely free
- No paid services required
- Runs on any laptop
- Production-ready architecture
- Professional UI/UX design
