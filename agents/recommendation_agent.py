import structlog
from typing import Dict, Any
from models.travel import TravelPreferences
from tools.mcp_client import mcp_client

logger = structlog.get_logger(__name__)


class RecommendationAgent:
    """Agent responsible for gathering place and restaurant recommendations.

    Uses MCP tools to find attractions, restaurants, and hotels
    that match the traveler's preferences.
    """

    def __init__(self) -> None:
        self.mcp = mcp_client

    async def execute(
        self, destination: str, preferences: TravelPreferences
    ) -> Dict[str, Any]:
        """Execute recommendation gathering.

        Args:
            destination: The travel destination.
            preferences: Travel preferences.

        Returns:
            Recommendations for attractions, restaurants, and hotels.
        """
        logger.info("recommendation_agent_start", destination=destination)

        attractions = await self._get_attractions(destination)
        restaurants = await self._get_restaurants(destination, preferences)
        hotels = await self._get_hotels(destination, preferences)
        local_tips = await self._get_local_tips(destination)

        result = {
            "destination": destination,
            "attractions": attractions,
            "restaurants": restaurants,
            "hotels": hotels,
            "local_tips": local_tips,
            "total_recommendations": len(attractions) + len(restaurants) + len(hotels),
        }

        logger.info(
            "recommendation_agent_complete",
            attractions=len(attractions),
            restaurants=len(restaurants),
            hotels=len(hotels),
        )

        return result

    async def _get_attractions(self, destination: str) -> list:
        """Get attraction recommendations."""
        try:
            result = await self.mcp.search_places(destination, "attractions")
            return result.get("places", [])
        except Exception as e:
            logger.warning("attractions_fetch_failed", error=str(e))
            return []

    async def _get_restaurants(self, destination: str, preferences: TravelPreferences) -> list:
        """Get restaurant recommendations based on food preferences."""
        food_prefs = preferences.food_preferences
        primary_cuisine = food_prefs[0] if food_prefs else "local"

        try:
            result = await self.mcp.restaurant_lookup(destination, primary_cuisine)
            return result.get("restaurants", [])
        except Exception as e:
            logger.warning("restaurants_fetch_failed", error=str(e))
            return []

    async def _get_hotels(self, destination: str, preferences: TravelPreferences) -> list:
        """Get hotel recommendations based on accommodation preference."""
        try:
            result = await self.mcp.hotel_lookup(destination, preferences.accommodation.value)
            return result.get("hotels", [])
        except Exception as e:
            logger.warning("hotels_fetch_failed", error=str(e))
            return []

    async def _get_local_tips(self, destination: str) -> list:
        """Get local tips and cultural information."""
        try:
            result = await self.mcp.get_local_tips(destination)
            tips = []
            cultural_tips = result.get("cultural_tips", [])
            for tip in cultural_tips:
                tips.append({
                    "category": "Culture",
                    "tip": tip,
                    "importance": "medium",
                })
            return tips
        except Exception as e:
            logger.warning("local_tips_fetch_failed", error=str(e))
            return []


recommendation_agent = RecommendationAgent()
