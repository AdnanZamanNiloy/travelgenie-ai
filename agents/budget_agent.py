import json
import structlog
from typing import Dict, Any
from models.travel import TravelRequest
from services.gemini_service import gemini_service

logger = structlog.get_logger(__name__)


class BudgetAgent:
    """Agent responsible for creating detailed budget breakdowns.

    Analyzes the travel request and itinerary to produce
    a comprehensive budget allocation.
    """

    def __init__(self) -> None:
        self.gemini = gemini_service

    async def execute(
        self, request: TravelRequest, itinerary_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute budget planning.

        Args:
            request: The travel request.
            itinerary_data: Generated itinerary data.

        Returns:
            Complete budget breakdown.
        """
        logger.info("budget_agent_start", destination=request.destination, budget=request.budget)

        context = {
            "destination": request.destination,
            "num_days": request.num_days,
            "budget": request.budget,
            "num_travelers": request.num_travelers,
            "accommodation": request.preferences.accommodation.value,
            "transportation": request.preferences.transportation.value,
        }

        total_activities_cost = self._calculate_activities_cost(itinerary_data)
        context["activities_cost"] = total_activities_cost

        try:
            gemini_response = await self.gemini.generate_budget_breakdown(context)
            budget = self._parse_response(gemini_response, request)
        except Exception as e:
            logger.warning("budget_gemini_fallback", error=str(e))
            budget = self._generate_fallback(request)

        budget = self._validate_budget(budget, request.budget)

        logger.info("budget_agent_complete", total=budget.get("total", 0))

        return budget

    def _calculate_activities_cost(self, itinerary_data: Dict[str, Any]) -> float:
        """Calculate total activities cost from itinerary."""
        total = 0.0
        daily_plans = itinerary_data.get("daily_plans", [])
        if isinstance(daily_plans, list):
            for day in daily_plans:
                if isinstance(day, dict):
                    activities = day.get("activities", [])
                    if isinstance(activities, list):
                        for activity in activities:
                            if isinstance(activity, dict):
                                total += activity.get("estimated_cost", 0)
        return total

    def _parse_response(self, text: str, request: TravelRequest) -> Dict[str, Any]:
        """Parse Gemini response into budget breakdown."""
        try:
            json_start = text.find("{")
            json_end = text.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = text[json_start:json_end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        return self._generate_fallback(request)

    def _generate_fallback(self, request: TravelRequest) -> Dict[str, Any]:
        """Generate fallback budget breakdown."""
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

    def _validate_budget(self, budget: Dict[str, Any], total_budget: float) -> Dict[str, Any]:
        """Validate and adjust budget to match total budget."""
        categories = ["accommodation", "transportation", "food", "activities", "shopping", "emergency"]

        calculated_total = sum(budget.get(cat, 0) for cat in categories)

        if calculated_total > 0 and abs(calculated_total - total_budget) > 1:
            factor = total_budget / calculated_total
            for cat in categories:
                if cat in budget:
                    budget[cat] = round(budget[cat] * factor, 2)

        budget["total"] = total_budget
        return budget


budget_agent = BudgetAgent()
