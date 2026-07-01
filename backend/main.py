from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List
import uuid
import structlog
import json

from config.settings import settings
from models.travel import TravelRequest, TravelPreferences, TransportType, AccommodationType
from agents.planner_agent import planner_agent
from services.export_service import export_service
from backend.security import security

logger = structlog.get_logger(__name__)

app = FastAPI(
    title="TravelGenie API",
    description="AI-Powered Intelligent Travel Planner powered by Google Gemini and MCP",
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

itinerary_cache = {}


class TravelRequestAPI(BaseModel):
    """API model for travel requests."""
    destination: str = Field(..., min_length=2, max_length=200, description="Travel destination city/country")
    budget: float = Field(..., gt=0, le=1000000, description="Total budget in USD")
    num_days: int = Field(..., ge=1, le=30, description="Number of travel days (1-30)")
    travel_dates: Optional[str] = Field(None, description="Preferred travel dates (e.g., 2025-06-15)")
    num_travelers: int = Field(default=1, ge=1, le=20, description="Number of travelers (1-20)")
    interests: List[str] = Field(default=["sightseeing", "culture", "food"], description="Travel interests")
    food_preferences: List[str] = Field(default=["local cuisine"], description="Food preferences")
    transportation: str = Field(default="public_transport", description="Transportation preference")
    accommodation: str = Field(default="mid_range", description="Accommodation preference")
    special_requirements: str = Field(default="", description="Any special requirements")


class HealthResponse(BaseModel):
    status: str
    version: str
    agents: dict


class ErrorResponse(BaseModel):
    error: str
    detail: str


@app.get("/", tags=["Root"])
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "AI-Powered Intelligent Travel Planner",
        "docs": "/docs",
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        agents=planner_agent.get_agent_status(),
    )


@app.post("/api/v1/plan-trip", tags=["Planning"])
async def plan_trip(request: TravelRequestAPI, bg: BackgroundTasks):
    """Create a complete travel itinerary.

    Accepts travel preferences and returns a comprehensive itinerary
    with daily plans, budget breakdown, packing list, and local tips.
    """
    client_id = f"api_{uuid.uuid4().hex[:8]}"

    security_check = security.check_request(client_id, request.destination)
    if not security_check["allowed"]:
        raise HTTPException(
            status_code=429 if security_check["reason"] == "rate_limit" else 403,
            detail=security_check.get("reason", "Request denied"),
        )

    validation = security.validate_travel_request(request.model_dump())
    if not validation["valid"]:
        raise HTTPException(status_code=422, detail={"errors": validation["errors"]})

    try:
        transport_map = {
            "walking": TransportType.WALKING,
            "driving": TransportType.DRIVING,
            "public_transport": TransportType.PUBLIC_TRANSPORT,
            "bicycling": TransportType.BICYCLING,
        }
        accommodation_map = {
            "budget": AccommodationType.BUDGET,
            "mid_range": AccommodationType.MID_RANGE,
            "luxury": AccommodationType.LUXURY,
            "hostel": AccommodationType.HOSTEL,
            "airbnb": AccommodationType.AIRBNB,
        }

        travel_request = TravelRequest(
            destination=request.destination,
            budget=request.budget,
            num_days=request.num_days,
            travel_dates=request.travel_dates,
            num_travelers=request.num_travelers,
            preferences=TravelPreferences(
                interests=request.interests,
                food_preferences=request.food_preferences,
                transportation=transport_map.get(request.transportation, TransportType.PUBLIC_TRANSPORT),
                accommodation=accommodation_map.get(request.accommodation, AccommodationType.MID_RANGE),
                special_requirements=request.special_requirements,
            ),
        )

        result = await planner_agent.plan_trip(travel_request)

        trip_id = uuid.uuid4().hex[:12]
        itinerary_cache[trip_id] = result

        return {
            "trip_id": trip_id,
            "status": "success",
            "itinerary": result,
        }

    except Exception as e:
        logger.error("trip_planning_failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Trip planning failed: {str(e)}")


@app.get("/api/v1/trip/{trip_id}", tags=["Retrieval"])
async def get_trip(trip_id: str):
    """Retrieve a previously generated trip itinerary."""
    if trip_id not in itinerary_cache:
        raise HTTPException(status_code=404, detail="Trip not found")
    return {"trip_id": trip_id, "itinerary": itinerary_cache[trip_id]}


@app.get("/api/v1/export/{trip_id}/{format_type}", tags=["Export"])
async def export_trip(trip_id: str, format_type: str):
    """Export a trip itinerary in PDF, Markdown, or JSON format."""
    if trip_id not in itinerary_cache:
        raise HTTPException(status_code=404, detail="Trip not found")

    if format_type not in ("pdf", "markdown", "json"):
        raise HTTPException(status_code=400, detail="Format must be pdf, markdown, or json")

    itinerary = itinerary_cache[trip_id]

    try:
        if format_type == "pdf":
            from fastapi.responses import StreamingResponse
            import io

            pdf_bytes = await export_service.export_pdf(itinerary)
            return StreamingResponse(
                io.BytesIO(pdf_bytes),
                media_type="application/pdf",
                headers={"Content-Disposition": f"attachment; filename=travelgenie-{trip_id}.pdf"},
            )

        elif format_type == "markdown":
            from fastapi.responses import PlainTextResponse

            md_content = await export_service.export_markdown(itinerary)
            return PlainTextResponse(
                md_content,
                headers={"Content-Disposition": f"attachment; filename=travelgenie-{trip_id}.md"},
            )

        else:
            json_content = await export_service.export_json(itinerary)
            return JSONResponse(
                content=json.loads(json_content),
                headers={"Content-Disposition": f"attachment; filename=travelgenie-{trip_id}.json"},
            )

    except Exception as e:
        logger.error("export_failed", format=format_type, error=str(e))
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@app.get("/api/v1/validate", tags=["Validation"])
async def validate_input(text: str, field: str = "destination"):
    """Validate user input for security and format issues."""
    result = security.input_validator.validate_text_input(text, field)
    return result


def start_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    """Start the FastAPI server."""
    import uvicorn
    uvicorn.run(app, host=host, port=port, log_level=settings.LOG_LEVEL.lower())


if __name__ == "__main__":
    start_server()
