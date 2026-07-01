import json
import structlog
from typing import Dict, Any, Optional
from models.travel import (
    TravelRequest,
    Itinerary,
    DayPlan,
    Activity,
    BudgetBreakdown,
    WeatherInfo,
    PackingChecklist,
    EmergencyContact,
    LocalTip,
)
from tools.mcp_client import mcp_client
from services.gemini_service import gemini_service

logger = structlog.get_logger(__name__)


class ItineraryService:
    """Service for coordinating itinerary generation.

    Orchestrates data gathering from MCP tools and Gemini generation
    to produce complete travel itineraries.
    """

    def __init__(self) -> None:
        self.mcp = mcp_client
        self.gemini = gemini_service

    async def create_itinerary(self, request: TravelRequest) -> Dict[str, Any]:
        """Create a complete itinerary for a travel request.

        Args:
            request: The travel request containing all user preferences.

        Returns:
            Dictionary containing the complete itinerary data.
        """
        logger.info("creating_itinerary", destination=request.destination, days=request.num_days)

        context = await self._gather_data(request)

        itinerary_text = await self.gemini.generate_itinerary(context)

        itinerary = await self._parse_itinerary(itinerary_text, context, request)

        budget_text = await self.gemini.generate_budget_breakdown(context)
        budget = self._parse_budget(budget_text, request)

        packing_text = await self.gemini.generate_packing_list(context)
        packing = self._parse_packing(packing_text)

        tips_text = await self.gemini.generate_local_tips(context)
        tips = self._parse_tips(tips_text)

        emergency_text = await self.gemini.generate_emergency_contacts(request.destination)
        emergency = self._parse_emergency(emergency_text)

        return {
            "destination": request.destination,
            "country": context.get("local_tips", {}).get("country", ""),
            "num_days": request.num_days,
            "num_travelers": request.num_travelers,
            "total_budget": request.budget,
            "daily_plans": itinerary.get("daily_plans", []),
            "budget_breakdown": budget,
            "packing_checklist": packing,
            "emergency_contacts": emergency,
            "local_tips": tips,
            "weather_summary": self._format_weather_summary(context.get("weather", [])),
            "overview": itinerary.get("overview", ""),
        }

    async def _gather_data(self, request: TravelRequest) -> Dict[str, Any]:
        """Gather data from MCP tools for the travel request."""
        context: Dict[str, Any] = {
            "destination": request.destination,
            "num_days": request.num_days,
            "budget": request.budget,
            "num_travelers": request.num_travelers,
            "preferences": request.preferences.model_dump() if hasattr(request.preferences, 'model_dump') else {},
            "travel_dates": request.travel_dates or "Flexible",
        }

        try:
            weather_result = await self.mcp.get_weather(request.destination)
            context["weather"] = weather_result.get("forecasts", [])
        except Exception as e:
            logger.warning("weather_fetch_failed", error=str(e))
            context["weather"] = []

        try:
            places_result = await self.mcp.search_places(request.destination, "attractions")
            context["places"] = places_result.get("places", [])
        except Exception as e:
            logger.warning("places_fetch_failed", error=str(e))
            context["places"] = []

        try:
            restaurants_result = await self.mcp.restaurant_lookup(request.destination, "local")
            context["restaurants"] = restaurants_result.get("restaurants", [])
        except Exception as e:
            logger.warning("restaurants_fetch_failed", error=str(e))
            context["restaurants"] = []

        try:
            hotels_result = await self.mcp.hotel_lookup(
                request.destination, request.preferences.accommodation.value
            )
            context["hotels"] = hotels_result.get("hotels", [])
        except Exception as e:
            logger.warning("hotels_fetch_failed", error=str(e))
            context["hotels"] = []

        try:
            tips_result = await self.mcp.get_local_tips(request.destination)
            context["local_tips"] = tips_result
        except Exception as e:
            logger.warning("tips_fetch_failed", error=str(e))
            context["local_tips"] = {}

        return context

    async def _parse_itinerary(
        self, text: str, context: Dict[str, Any], request: TravelRequest
    ) -> Dict[str, Any]:
        """Parse the Gemini-generated itinerary text into structured data."""
        try:
            json_start = text.find("{")
            json_end = text.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = text[json_start:json_end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        return self._generate_fallback_itinerary(context, request)

    def _generate_fallback_itinerary(
        self, context: Dict[str, Any], request: TravelRequest
    ) -> Dict[str, Any]:
        """Generate a fallback itinerary when parsing fails."""
        places = context.get("places", [])
        restaurants = context.get("restaurants", [])

        daily_plans = []
        for day_num in range(1, request.num_days + 1):
            activities = []
            if places:
                for i, place in enumerate(places[day_num * 3:day_num * 3 + 3]):
                    activities.append({
                        "time": f"{9 + i * 3}:00",
                        "title": place.get("name", f"Visit {place.get('category', 'attraction')}"),
                        "description": f"Explore {place.get('name', 'this location')}",
                        "location": place.get("name", ""),
                        "category": place.get("category", "sightseeing"),
                        "estimated_cost": 20.0,
                        "duration_hours": 2.0,
                        "tips": "Check opening hours before visiting",
                    })

            daily_plans.append({
                "day_number": day_num,
                "theme": f"Day {day_num}: Exploration",
                "activities": activities if activities else [
                    {
                        "time": "10:00",
                        "title": "Morning Walk",
                        "description": "Explore the city center",
                        "category": "sightseeing",
                        "estimated_cost": 0,
                        "duration_hours": 2.0,
                        "tips": "Wear comfortable shoes",
                    }
                ],
            })

        return {
            "daily_plans": daily_plans,
            "overview": f"Explore {request.destination} over {request.num_days} days with a budget of ${request.budget}",
        }

    def _parse_budget(self, text: str, request: TravelRequest) -> Dict[str, Any]:
        """Parse budget breakdown from Gemini response."""
        try:
            json_start = text.find("{")
            json_end = text.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = text[json_start:json_end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        budget = request.budget
        return {
            "accommodation": budget * 0.30,
            "transportation": budget * 0.15,
            "food": budget * 0.25,
            "activities": budget * 0.20,
            "shopping": budget * 0.05,
            "emergency": budget * 0.05,
            "total": budget,
            "per_person": budget / max(request.num_travelers, 1),
            "currency": "USD",
        }

    def _parse_packing(self, text: str) -> Dict[str, Any]:
        """Parse packing checklist from Gemini response."""
        try:
            json_start = text.find("{")
            json_end = text.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = text[json_start:json_end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        return {
            "clothing": ["T-shirts", "Pants/shorts", "Underwear", "Socks", "Comfortable shoes", "Jacket"],
            "toiletries": ["Toothbrush", "Toothpaste", "Deodorant", "Sunscreen", "Medications"],
            "electronics": ["Phone + charger", "Power bank", "Camera", "Adapter"],
            "documents": ["Passport", "Travel insurance", "Boarding pass", "Hotel reservation"],
            "miscellaneous": ["Reusable water bottle", "Snacks", "Travel pillow", "Small backpack"],
        }

    def _parse_tips(self, text: str) -> list:
        """Parse local tips from Gemini response."""
        try:
            json_start = text.find("[")
            json_end = text.rfind("]") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = text[json_start:json_end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        return [
            {"category": "Safety", "tip": "Keep your belongings secure", "importance": "high"},
            {"category": "Culture", "tip": "Learn basic local greetings", "importance": "medium"},
            {"category": "Money", "tip": "Carry small denominations", "importance": "medium"},
            {"category": "Transport", "tip": "Research public transport options", "importance": "medium"},
        ]

    def _parse_emergency(self, text: str) -> list:
        """Parse emergency contacts from Gemini response."""
        try:
            json_start = text.find("[")
            json_end = text.rfind("]") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = text[json_start:json_end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        return [
            {"service": "Police", "number": "112", "description": "Emergency police services"},
            {"service": "Fire", "number": "112", "description": "Fire department"},
            {"service": "Ambulance", "number": "112", "description": "Medical emergency"},
            {"service": "Tourist Helpline", "number": "112", "description": "Tourist assistance"},
        ]

    def _format_weather_summary(self, weather: list) -> str:
        """Format weather data into a readable summary."""
        if not weather:
            return "Weather data not available"

        summaries = []
        for w in weather[:3]:
            summaries.append(
                f"{w.get('date', 'N/A')}: {w.get('description', 'Unknown')}, "
                f"{w.get('temperature_high', 0)}°C/{w.get('temperature_low', 0)}°C"
            )
        return " | ".join(summaries)


itinerary_service = ItineraryService()
