import json
import structlog
from typing import Dict, Any, Optional, List
from models.travel import TravelRequest
from services.gemini_service import gemini_service, _extract_json
from services.fallbacks import (
    get_emergency_contacts,
    get_packing_checklist,
    get_local_tips,
)
from tools.mcp_client import mcp_client

logger = structlog.get_logger(__name__)


class ItineraryAgent:
    """Agent responsible for creating complete travel itineraries.

    Generates day-by-day plans, packing checklists, emergency contacts,
    and local tips using Gemini AI with intelligent fallbacks.
    """

    def __init__(self) -> None:
        self.gemini = gemini_service
        self.mcp = mcp_client

    async def execute(
        self,
        request: TravelRequest,
        weather_data: Optional[Dict[str, Any]] = None,
        recommendations: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Execute the full itinerary creation process.

        Generates all sections: daily plans, packing checklist,
        emergency contacts, and local tips.
        """
        logger.info(
            "itinerary_agent_start",
            destination=request.destination,
            days=request.num_days,
        )

        context = self._build_context(request, weather_data, recommendations)

        itinerary = await self._generate_itinerary(context, request)
        logger.info("itinerary_generated", days=len(itinerary.get("daily_plans", [])))

        packing = await self._generate_packing(context, request)
        logger.info("packing_generated", categories=len(packing))

        emergency = await self._generate_emergency(request.destination)
        logger.info("emergency_generated", contacts=len(emergency))

        tips = await self._generate_tips(context, request)
        logger.info("tips_generated", count=len(tips))

        result = {
            "destination": request.destination,
            "country": context.get("local_tips", {}).get("country", ""),
            "num_days": request.num_days,
            "num_travelers": request.num_travelers,
            "total_budget": request.budget,
            "daily_plans": itinerary.get("daily_plans", []),
            "overview": itinerary.get("overview", ""),
            "packing_checklist": packing,
            "emergency_contacts": emergency,
            "local_tips": tips,
        }

        result = self._enrich_with_places(result, request.destination)

        logger.info(
            "itinerary_agent_complete",
            days=len(result["daily_plans"]),
            packing_categories=len(packing),
            emergency_contacts=len(emergency),
            tips_count=len(tips),
        )

        return result

    def _build_context(
        self,
        request: TravelRequest,
        weather_data: Optional[Dict[str, Any]],
        recommendations: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Build context for generation."""
        context: Dict[str, Any] = {
            "destination": request.destination,
            "num_days": request.num_days,
            "budget": request.budget,
            "num_travelers": request.num_travelers,
            "preferences": request.preferences.model_dump() if hasattr(request.preferences, 'model_dump') else {},
            "travel_dates": request.travel_dates or "Flexible",
        }

        if weather_data:
            context["weather"] = weather_data.get("forecasts", [])

        if recommendations:
            context["places"] = recommendations.get("attractions", [])
            context["restaurants"] = recommendations.get("restaurants", [])
            context["hotels"] = recommendations.get("hotels", [])

        return context

    async def _generate_itinerary(
        self, context: Dict[str, Any], request: TravelRequest
    ) -> Dict[str, Any]:
        """Generate the day-by-day itinerary via Gemini."""
        try:
            raw = await self.gemini.generate_itinerary(context)
            parsed = _extract_json(raw)

            if isinstance(parsed, dict) and "daily_plans" in parsed:
                logger.info("itinerary_gemini_success", days=len(parsed["daily_plans"]))
                return parsed

            logger.warning("itinerary_gemini_invalid", type=type(parsed).__name__)
        except Exception as e:
            logger.error("itinerary_gemini_failed", error=str(e))

        return self._fallback_itinerary(request)

    async def _generate_packing(
        self, context: Dict[str, Any], request: TravelRequest
    ) -> Dict[str, List[str]]:
        """Generate packing checklist via Gemini with fallback."""
        weather_desc = ""
        if context.get("weather"):
            weather_desc = context["weather"][0].get("description", "")

        interests = context.get("preferences", {}).get("interests", []) if isinstance(context.get("preferences"), dict) else []

        try:
            raw = await self.gemini.generate_packing_list(context)
            parsed = _extract_json(raw)

            if isinstance(parsed, dict) and self._validate_packing(parsed):
                logger.info("packing_gemini_success")
                return parsed

            logger.warning("packing_gemini_invalid", parsed=parsed)
        except Exception as e:
            logger.error("packing_gemini_failed", error=str(e))

        logger.info("packing_using_fallback", destination=request.destination)
        return get_packing_checklist(
            destination=request.destination,
            num_days=request.num_days,
            weather_desc=weather_desc,
            interests=interests,
        )

    async def _generate_emergency(self, destination: str) -> List[Dict[str, str]]:
        """Generate emergency contacts via Gemini with fallback."""
        try:
            raw = await self.gemini.generate_emergency_contacts(destination)
            parsed = _extract_json(raw)

            if isinstance(parsed, list) and self._validate_emergency(parsed):
                logger.info("emergency_gemini_success", count=len(parsed))
                return parsed

            logger.warning("emergency_gemini_invalid", parsed=parsed)
        except Exception as e:
            logger.error("emergency_gemini_failed", error=str(e))

        logger.info("emergency_using_fallback", destination=destination)
        return get_emergency_contacts(destination)

    async def _generate_tips(
        self, context: Dict[str, Any], request: TravelRequest
    ) -> List[Dict[str, str]]:
        """Generate local tips via Gemini with fallback."""
        interests = context.get("preferences", {}).get("interests", []) if isinstance(context.get("preferences"), dict) else []

        try:
            raw = await self.gemini.generate_local_tips(context)
            parsed = _extract_json(raw)

            if isinstance(parsed, list) and self._validate_tips(parsed):
                logger.info("tips_gemini_success", count=len(parsed))
                return parsed

            logger.warning("tips_gemini_invalid", parsed=parsed)
        except Exception as e:
            logger.error("tips_gemini_failed", error=str(e))

        logger.info("tips_using_fallback", destination=request.destination)
        return get_local_tips(request.destination, interests)

    def _validate_packing(self, data: Dict) -> bool:
        """Validate packing checklist has meaningful content."""
        required_keys = ["clothing", "toiletries", "electronics", "documents", "miscellaneous"]
        for key in required_keys:
            items = data.get(key, [])
            if not isinstance(items, list) or len(items) < 2:
                return False
        return True

    def _validate_emergency(self, data: list) -> bool:
        """Validate emergency contacts list."""
        if not isinstance(data, list) or len(data) < 3:
            return False
        for item in data:
            if not isinstance(item, dict):
                return False
            if not item.get("service") or not item.get("number"):
                return False
        return True

    def _validate_tips(self, data: list) -> bool:
        """Validate local tips list."""
        if not isinstance(data, list) or len(data) < 3:
            return False
        for item in data:
            if not isinstance(item, dict):
                return False
            if not item.get("tip"):
                return False
        return True

    def _fallback_itinerary(self, request: TravelRequest) -> Dict[str, Any]:
        """Generate a complete fallback itinerary."""
        daily_plans = []
        for day_num in range(1, request.num_days + 1):
            daily_plans.append({
                "day_number": day_num,
                "theme": f"Day {day_num}: Discover {request.destination}",
                "activities": [
                    {
                        "time": "09:00",
                        "title": "Morning Exploration",
                        "description": f"Start your day exploring {request.destination}",
                        "category": "sightseeing",
                        "estimated_cost": 20.0,
                        "duration_hours": 3.0,
                        "tips": "Wear comfortable shoes",
                    },
                    {
                        "time": "12:30",
                        "title": "Lunch",
                        "description": "Enjoy local cuisine at a nearby restaurant",
                        "category": "food",
                        "estimated_cost": 25.0,
                        "duration_hours": 1.5,
                        "tips": "Try the local specialties",
                    },
                    {
                        "time": "14:00",
                        "title": "Afternoon Activity",
                        "description": "Continue exploring the city",
                        "category": "sightseeing",
                        "estimated_cost": 20.0,
                        "duration_hours": 3.0,
                        "tips": "Stay hydrated",
                    },
                    {
                        "time": "18:00",
                        "title": "Dinner",
                        "description": "Evening dining experience",
                        "category": "food",
                        "estimated_cost": 40.0,
                        "duration_hours": 2.0,
                        "tips": "Make reservations in advance",
                    },
                ],
                "transportation_tips": "Use public transport or walk to explore",
            })

        return {
            "daily_plans": daily_plans,
            "overview": f"Explore {request.destination} over {request.num_days} days with a budget of ${request.budget:,.0f}",
        }

    async def _enrich_with_places_async(
        self, result: Dict[str, Any], destination: str
    ) -> Dict[str, Any]:
        """Enrich itinerary with real places data from MCP."""
        try:
            places_data = await self.mcp.search_places(destination, "attractions")
            places = places_data.get("places", [])

            if not places:
                return result

            daily_plans = result.get("daily_plans", [])
            place_index = 0

            for day in daily_plans:
                activities = day.get("activities", [])
                for activity in activities:
                    if activity.get("category") == "sightseeing" and place_index < len(places):
                        place = places[place_index]
                        activity["location"] = place.get("name", activity.get("location", ""))
                        activity["latitude"] = place.get("latitude")
                        activity["longitude"] = place.get("longitude")
                        place_index += 1

        except Exception as e:
            logger.warning("places_enrichment_failed", error=str(e))

        return result

    def _enrich_with_places(
        self, result: Dict[str, Any], destination: str
    ) -> Dict[str, Any]:
        """Enrich itinerary with real places data (sync wrapper)."""
        try:
            import asyncio
            loop = asyncio.get_event_loop()
            if loop.is_running():
                return result
            return loop.run_until_complete(
                self._enrich_with_places_async(result, destination)
            )
        except Exception as e:
            logger.warning("places_enrichment_failed", error=str(e))
            return result


itinerary_agent = ItineraryAgent()
