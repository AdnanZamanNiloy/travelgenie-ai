import structlog
from typing import Dict, Any
from tools.mcp_client import mcp_client

logger = structlog.get_logger(__name__)


class WeatherAgent:
    """Agent responsible for gathering and analyzing weather data.

    Fetches weather forecasts for the destination and provides
    weather-aware recommendations for trip planning.
    """

    def __init__(self) -> None:
        self.mcp = mcp_client

    async def execute(self, destination: str, num_days: int) -> Dict[str, Any]:
        """Execute weather data gathering.

        Args:
            destination: The travel destination.
            num_days: Number of travel days.

        Returns:
            Weather forecast and analysis.
        """
        logger.info("weather_agent_start", destination=destination, days=num_days)

        try:
            weather_result = await self.mcp.get_weather(destination)
            forecasts = weather_result.get("forecasts", [])
        except Exception as e:
            logger.error("weather_fetch_failed", error=str(e))
            forecasts = []

        analysis = self._analyze_weather(forecasts, num_days)

        packing_suggestions = self._suggest_packing(analysis)

        activity_suggestions = self._suggest_activities(analysis)

        result = {
            "destination": destination,
            "forecasts": forecasts[:num_days],
            "summary": analysis.get("summary", "Weather data not available"),
            "average_high": analysis.get("average_high", 0),
            "average_low": analysis.get("average_low", 0),
            "rainy_days": analysis.get("rainy_days", 0),
            "packing_suggestions": packing_suggestions,
            "activity_suggestions": activity_suggestions,
            "weather_alerts": analysis.get("alerts", []),
        }

        logger.info(
            "weather_agent_complete",
            forecasts=len(forecasts),
            avg_high=analysis.get("average_high", 0),
        )

        return result

    def _analyze_weather(self, forecasts: list, num_days: int) -> Dict[str, Any]:
        """Analyze weather forecasts for patterns and averages."""
        if not forecasts:
            return {
                "summary": "Weather data not available",
                "average_high": 25,
                "average_low": 15,
                "rainy_days": 0,
                "alerts": [],
            }

        relevant = forecasts[:num_days]

        temps_high = [f.get("temperature_high") or 0 for f in relevant]
        temps_low = [f.get("temperature_low") or 0 for f in relevant]
        rain_chances = [f.get("precipitation_chance") or 0 for f in relevant]

        avg_high = sum(temps_high) / len(temps_high) if temps_high else 0
        avg_low = sum(temps_low) / len(temps_low) if temps_low else 0
        rainy_days = sum(1 for r in rain_chances if r > 50)

        if avg_high > 35:
            summary = f"Very hot weather expected (avg {avg_high:.0f}°C). Stay hydrated and avoid midday sun."
        elif avg_high > 25:
            summary = f"Pleasant warm weather (avg {avg_high:.0f}°C). Great for outdoor activities."
        elif avg_high > 15:
            summary = f"Mild weather (avg {avg_high:.0f}°C). Light layers recommended."
        else:
            summary = f"Cool weather expected (avg {avg_high:.0f}°C). Pack warm clothing."

        if rainy_days > 0:
            summary += f" {rainy_days} rainy day(s) expected. Bring an umbrella."

        alerts = []
        if avg_high > 35:
            alerts.append("Heat advisory: Stay hydrated and avoid prolonged outdoor exposure")
        if rainy_days > len(relevant) // 2:
            alerts.append("High precipitation expected: Plan indoor alternatives")
        if avg_low < 5:
            alerts.append("Cold temperatures: Pack warm layers")

        return {
            "summary": summary,
            "average_high": round(avg_high, 1),
            "average_low": round(avg_low, 1),
            "rainy_days": rainy_days,
            "alerts": alerts,
        }

    def _suggest_packing(self, analysis: Dict[str, Any]) -> list:
        """Suggest packing items based on weather."""
        suggestions = []
        avg_high = analysis.get("average_high", 25)
        rainy_days = analysis.get("rainy_days", 0)

        if avg_high > 30:
            suggestions.extend(["Sunscreen SPF 50+", "Sunglasses", "Hat", "Light cotton clothes", "Reusable water bottle"])
        elif avg_high > 20:
            suggestions.extend(["Light jacket", "Sunglasses", "Comfortable walking shoes"])
        else:
            suggestions.extend(["Warm jacket", "Layers", "Warm accessories", "Closed-toe shoes"])

        if rainy_days > 0:
            suggestions.extend(["Compact umbrella", "Waterproof jacket", "Waterproof bag"])

        return suggestions

    def _suggest_activities(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Suggest activities based on weather conditions."""
        avg_high = analysis.get("average_high", 25)
        rainy_days = analysis.get("rainy_days", 0)

        outdoor = []
        indoor = []

        if avg_high > 25:
            outdoor = ["Beach visit", "Park exploration", "Walking tour", "Outdoor dining"]
        else:
            outdoor = ["City walk", "Garden visit", "Market exploration"]

        if rainy_days > 0:
            indoor = ["Museum visit", "Local market", "Cooking class", "Shopping mall", "Spa visit"]
        else:
            indoor = ["Museum visit", "Local cooking class"]

        return {"outdoor": outdoor, "indoor": indoor}


weather_agent = WeatherAgent()
