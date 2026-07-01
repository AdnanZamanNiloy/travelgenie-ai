import structlog
from typing import Dict, Any, List
from models.travel import TravelRequest
from agents.itinerary_agent import itinerary_agent
from agents.budget_agent import budget_agent
from agents.weather_agent import weather_agent
from agents.recommendation_agent import recommendation_agent

logger = structlog.get_logger(__name__)


class PlannerAgent:
    """Planner Agent that coordinates all specialized travel agents.

    This is the top-level orchestrator in the multi-agent system.
    It analyzes the user's travel request, determines which agents
    should execute, and coordinates the overall trip planning process.
    """

    def __init__(self) -> None:
        self.itinerary = itinerary_agent
        self.budget = budget_agent
        self.weather = weather_agent
        self.recommendation = recommendation_agent

    async def plan_trip(self, request: TravelRequest) -> Dict[str, Any]:
        """Plan a complete trip by coordinating all specialized agents.

        Args:
            request: The user's travel request.

        Returns:
            Complete trip plan with itinerary, budget, weather, and recommendations.
        """
        logger.info(
            "planner_start",
            destination=request.destination,
            days=request.num_days,
            budget=request.budget,
        )

        execution_plan = self._create_execution_plan(request)
        logger.info("execution_plan", agents=execution_plan["agents"])

        results: Dict[str, Any] = {}

        weather_result = await self.weather.execute(
            destination=request.destination,
            num_days=request.num_days,
        )
        results["weather"] = weather_result
        logger.info("weather_complete", summary_len=len(weather_result.get("summary", "")))

        recommendation_result = await self.recommendation.execute(
            destination=request.destination,
            preferences=request.preferences,
        )
        results["recommendations"] = recommendation_result
        logger.info(
            "recommendations_complete",
            attractions=len(recommendation_result.get("attractions", [])),
            restaurants=len(recommendation_result.get("restaurants", [])),
        )

        itinerary_result = await self.itinerary.execute(
            request=request,
            weather_data=results["weather"],
            recommendations=results["recommendations"],
        )
        results["itinerary"] = itinerary_result
        logger.info(
            "itinerary_complete",
            days=len(itinerary_result.get("daily_plans", [])),
            packing_categories=len(itinerary_result.get("packing_checklist", {})),
            emergency_contacts=len(itinerary_result.get("emergency_contacts", [])),
            tips=len(itinerary_result.get("local_tips", [])),
        )

        budget_result = await self.budget.execute(
            request=request,
            itinerary_data=results["itinerary"],
        )
        results["budget"] = budget_result
        logger.info("budget_complete", total=budget_result.get("total", 0))

        final_plan = self._assemble_final_plan(results, request)

        self._validate_final_plan(final_plan)

        logger.info(
            "planner_complete",
            destination=request.destination,
            days=len(final_plan.get("daily_plans", [])),
            packing_categories=len(final_plan.get("packing_checklist", {})),
            emergency_contacts=len(final_plan.get("emergency_contacts", [])),
            tips=len(final_plan.get("local_tips", [])),
        )

        return final_plan

    def _create_execution_plan(self, request: TravelRequest) -> Dict[str, Any]:
        """Create an execution plan based on the travel request."""
        agents = [
            "weather_agent",
            "recommendation_agent",
            "itinerary_agent",
            "budget_agent",
        ]

        return {
            "agents": agents,
            "priority_order": ["weather", "recommendations", "itinerary", "budget"],
            "parallel_execution": False,
            "estimated_tokens": self._estimate_token_usage(request),
        }

    def _estimate_token_usage(self, request: TravelRequest) -> int:
        """Estimate token usage for the planning session."""
        base_tokens = 500
        day_tokens = request.num_days * 200
        budget_tokens = 100 if request.budget > 5000 else 0
        return base_tokens + day_tokens + budget_tokens

    def _assemble_final_plan(
        self, results: Dict[str, Any], request: TravelRequest
    ) -> Dict[str, Any]:
        """Assemble the final plan from all agent results.

        The itinerary agent now returns all sections directly.
        """
        itinerary = results.get("itinerary", {})
        budget = results.get("budget", {})
        weather = results.get("weather", {})
        recommendations = results.get("recommendations", {})

        packing = itinerary.get("packing_checklist", {})
        if not packing or not isinstance(packing, dict):
            from services.fallbacks import get_packing_checklist
            packing = get_packing_checklist(
                destination=request.destination,
                num_days=request.num_days,
            )

        emergency = itinerary.get("emergency_contacts", [])
        if not emergency or not isinstance(emergency, list) or len(emergency) == 0:
            from services.fallbacks import get_emergency_contacts
            emergency = get_emergency_contacts(request.destination)

        tips = itinerary.get("local_tips", [])
        if not tips or not isinstance(tips, list) or len(tips) == 0:
            from services.fallbacks import get_local_tips
            interests = request.preferences.interests if hasattr(request.preferences, 'interests') else []
            tips = get_local_tips(request.destination, interests)

        return {
            "destination": request.destination,
            "country": itinerary.get("country", ""),
            "num_days": request.num_days,
            "num_travelers": request.num_travelers,
            "total_budget": request.budget,
            "daily_plans": itinerary.get("daily_plans", []),
            "budget_breakdown": budget,
            "packing_checklist": packing,
            "emergency_contacts": emergency,
            "local_tips": tips,
            "weather_summary": weather.get("summary", ""),
            "overview": itinerary.get("overview", ""),
            "restaurant_recommendations": recommendations.get("restaurants", []),
            "hotel_recommendations": recommendations.get("hotels", []),
        }

    def _validate_final_plan(self, plan: Dict[str, Any]) -> None:
        """Log validation results for the final plan."""
        issues = []

        if not plan.get("daily_plans"):
            issues.append("missing_daily_plans")

        packing = plan.get("packing_checklist", {})
        if not packing or not isinstance(packing, dict):
            issues.append("missing_packing")
        else:
            total_items = sum(len(v) for v in packing.values() if isinstance(v, list))
            if total_items < 5:
                issues.append(f"packing_too_few_items:{total_items}")

        emergency = plan.get("emergency_contacts", [])
        if not emergency or len(emergency) < 3:
            issues.append(f"emergency_too_few:{len(emergency) if emergency else 0}")

        tips = plan.get("local_tips", [])
        if not tips or len(tips) < 3:
            issues.append(f"tips_too_few:{len(tips) if tips else 0}")

        if issues:
            logger.warning("plan_validation_issues", issues=issues)
        else:
            logger.info("plan_validation_passed")

    def get_agent_status(self) -> Dict[str, str]:
        """Get the status of all agents."""
        return {
            "planner": "active",
            "itinerary": "ready",
            "budget": "ready",
            "weather": "ready",
            "recommendation": "ready",
        }


planner_agent = PlannerAgent()
