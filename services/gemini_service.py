import google.generativeai as genai
import json
import structlog
from typing import Optional, Dict, Any, List
from config.settings import settings

logger = structlog.get_logger(__name__)


def _extract_json(text: str) -> Optional[Any]:
    """Robustly extract JSON from Gemini response text.

    Handles cases where Gemini wraps JSON in markdown code blocks
    or adds explanatory text before/after the JSON.
    """
    cleaned = text.strip()

    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]

    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]

    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    start = cleaned.find("{")
    end = cleaned.rfind("}") + 1
    if start >= 0 and end > start:
        try:
            return json.loads(cleaned[start:end])
        except json.JSONDecodeError:
            pass

    start = cleaned.find("[")
    end = cleaned.rfind("]") + 1
    if start >= 0 and end > start:
        try:
            return json.loads(cleaned[start:end])
        except json.JSONDecodeError:
            pass

    logger.warning("json_extraction_failed", text_preview=cleaned[:200])
    return None


class GeminiService:
    """Service for interacting with Google Gemini API.

    Provides methods for generating travel plans, itineraries,
    and recommendations using Google's Gemini model.
    """

    def __init__(self, api_key: Optional[str] = None) -> None:
        self._api_key = api_key or settings.GOOGLE_API_KEY
        if self._api_key:
            genai.configure(api_key=self._api_key)
        self._model: Optional[genai.GenerativeModel] = None

    @property
    def model(self) -> genai.GenerativeModel:
        if self._model is None:
            self._model = genai.GenerativeModel(
                model_name="gemini-2.0-flash",
                generation_config=genai.GenerationConfig(
                    temperature=0.7,
                    top_p=0.9,
                    top_k=40,
                    max_output_tokens=8192,
                ),
            )
        return self._model

    async def generate_itinerary(self, context: Dict[str, Any]) -> str:
        """Generate a complete travel itinerary using Gemini."""
        prompt = self._build_itinerary_prompt(context)

        try:
            response = await self.model.generate_content_async(prompt)
            logger.info("gemini_itinerary_response", length=len(response.text))
            return response.text
        except Exception as e:
            logger.error("gemini_generation_error", error=str(e))
            raise

    async def generate_budget_breakdown(self, context: Dict[str, Any]) -> str:
        """Generate a detailed budget breakdown."""
        prompt = self._build_budget_prompt(context)

        try:
            response = await self.model.generate_content_async(prompt)
            logger.info("gemini_budget_response", length=len(response.text))
            return response.text
        except Exception as e:
            logger.error("gemini_budget_error", error=str(e))
            raise

    async def generate_packing_list(self, context: Dict[str, Any]) -> str:
        """Generate a packing checklist."""
        prompt = self._build_packing_prompt(context)

        try:
            response = await self.model.generate_content_async(prompt)
            logger.info("gemini_packing_response", length=len(response.text))
            return response.text
        except Exception as e:
            logger.error("gemini_packing_error", error=str(e))
            raise

    async def generate_local_tips(self, context: Dict[str, Any]) -> str:
        """Generate local tips and cultural information."""
        prompt = self._build_tips_prompt(context)

        try:
            response = await self.model.generate_content_async(prompt)
            logger.info("gemini_tips_response", length=len(response.text))
            return response.text
        except Exception as e:
            logger.error("gemini_tips_error", error=str(e))
            raise

    async def generate_emergency_contacts(self, destination: str) -> str:
        """Generate emergency contact information."""
        prompt = self._build_emergency_prompt(destination)

        try:
            response = await self.model.generate_content_async(prompt)
            logger.info("gemini_emergency_response", length=len(response.text))
            return response.text
        except Exception as e:
            logger.error("gemini_emergency_error", error=str(e))
            raise

    def _build_budget_prompt(self, context: Dict[str, Any]) -> str:
        destination = context.get("destination", "Unknown")
        budget = context.get("budget", 1000)
        num_days = context.get("num_days", 3)
        num_travelers = context.get("num_travelers", 1)
        preferences = context.get("preferences", {})
        accommodation = preferences.get("accommodation", "mid_range") if isinstance(preferences, dict) else "mid_range"
        transport = preferences.get("transportation", "public_transport") if isinstance(preferences, dict) else "public_transport"

        return f"""You are a travel budget expert. Create a detailed budget breakdown for a trip to {destination}.

Trip details:
- Total budget: ${budget} USD
- Duration: {num_days} days
- Travelers: {num_travelers}
- Accommodation preference: {accommodation}
- Transportation: {transport}

You MUST respond with ONLY valid JSON. No explanations, no markdown, no text outside the JSON.
The JSON must have exactly this structure:
{{
  "accommodation": 600,
  "transportation": 300,
  "food": 500,
  "activities": 400,
  "shopping": 100,
  "emergency": 100,
  "total": 2000,
  "per_person": 1000,
  "currency": "USD"
}}

Rules:
- All values must be numbers (not strings)
- The total must equal the budget (${budget})
- per_person must equal total / {num_travelers}
- Distribute proportionally based on the accommodation preference
- Emergency fund should be 5% of total"""

    def _build_itinerary_prompt(self, context: Dict[str, Any]) -> str:
        destination = context.get("destination", "Unknown")
        days = context.get("num_days", 3)
        budget = context.get("budget", 1000)
        travelers = context.get("num_travelers", 1)
        preferences = context.get("preferences", {})
        weather = context.get("weather", [])
        places = context.get("places", [])
        restaurants = context.get("restaurants", [])

        interests = preferences.get("interests", ["sightseeing", "culture", "food"]) if isinstance(preferences, dict) else ["sightseeing", "culture", "food"]
        food_prefs = preferences.get("food_preferences", ["local cuisine"]) if isinstance(preferences, dict) else ["local cuisine"]
        transport = preferences.get("transportation", "public_transport") if isinstance(preferences, dict) else "public_transport"
        accommodation = preferences.get("accommodation", "mid_range") if isinstance(preferences, dict) else "mid_range"

        weather_text = ""
        if weather:
            weather_text = "\nWeather forecast:\n"
            for w in weather[:days]:
                weather_text += f"  - {w.get('date', 'N/A')}: {w.get('description', 'Unknown')}, {w.get('temperature_high', 0)}°C/{w.get('temperature_low', 0)}°C\n"

        places_text = ""
        if places:
            places_text = "\nAvailable attractions:\n"
            for p in places[:20]:
                places_text += f"  - {p.get('name', 'Unknown')} ({p.get('category', 'unknown')})\n"

        restaurants_text = ""
        if restaurants:
            restaurants_text = "\nAvailable restaurants:\n"
            for r in restaurants[:15]:
                restaurants_text += f"  - {r.get('name', 'Unknown')} ({r.get('cuisine', 'local')})\n"

        return f"""You are a professional travel planner. Create a detailed {days}-day travel itinerary for {destination}.

Travel Details:
- Destination: {destination}
- Duration: {days} days
- Travelers: {travelers}
- Budget: ${budget} USD total (${budget/days:.0f}/day)
- Interests: {', '.join(interests) if isinstance(interests, list) else interests}
- Food preferences: {', '.join(food_prefs) if isinstance(food_prefs, list) else food_prefs}
- Transportation: {transport}
- Accommodation: {accommodation}
{weather_text}{places_text}{restaurants_text}

You MUST respond with ONLY valid JSON. No explanations, no markdown, no text outside the JSON.
The JSON must have exactly this structure:
{{
  "overview": "A 2-3 sentence overview of the trip",
  "daily_plans": [
    {{
      "day_number": 1,
      "theme": "Day theme (e.g., Arrival and Exploration)",
      "activities": [
        {{
          "time": "09:00",
          "title": "Activity Name",
          "description": "Brief description",
          "location": "Location name",
          "category": "sightseeing",
          "estimated_cost": 25.0,
          "duration_hours": 2.0,
          "tips": "Helpful tip"
        }}
      ],
      "transportation_tips": "How to get around this day"
    }}
  ]
}}

Rules:
- Include morning, afternoon, and evening activities for EACH day
- Every activity must have a realistic time, cost, and duration
- Categories must be one of: sightseeing, food, shopping, culture, nature, adventure, relaxation
- Distribute the budget realistically across all days
- Total activities costs should not exceed the daily budget"""

    def _build_packing_prompt(self, context: Dict[str, Any]) -> str:
        destination = context.get("destination", "Unknown")
        num_days = context.get("num_days", 3)
        weather = context.get("weather", [])
        preferences = context.get("preferences", {})
        interests = preferences.get("interests", []) if isinstance(preferences, dict) else []

        weather_text = "moderate"
        if weather:
            first_day = weather[0] if weather else {}
            weather_text = first_day.get("description", "moderate")

        return f"""You are a travel packing expert. Create a packing checklist for a trip to {destination}.

Trip details:
- Duration: {num_days} days
- Weather: {weather_text}
- Activities: {', '.join(interests) if interests else 'sightseeing, dining'}

You MUST respond with ONLY valid JSON. No explanations, no markdown, no text outside the JSON.
The JSON must have exactly this structure:
{{
  "clothing": ["item1", "item2", "..."],
  "toiletries": ["item1", "item2", "..."],
  "electronics": ["item1", "item2", "..."],
  "documents": ["item1", "item2", "..."],
  "miscellaneous": ["item1", "item2", "..."]
}}

Rules:
- Each category must have at least 3 items
- Include weather-appropriate clothing
- Include travel essentials (passport, adapter, etc.)
- Be specific and practical
- Do NOT include items that are clearly unnecessary"""

    def _build_tips_prompt(self, context: Dict[str, Any]) -> str:
        destination = context.get("destination", "Unknown")
        preferences = context.get("preferences", {})
        interests = preferences.get("interests", []) if isinstance(preferences, dict) else []

        return f"""You are a local travel expert. Generate practical local tips for traveling to {destination}.

Interests: {', '.join(interests) if interests else 'general travel'}

You MUST respond with ONLY valid JSON. No explanations, no markdown, no text outside the JSON.
The JSON must be an array of objects with this exact structure:
[
  {{"category": "Safety", "tip": "Practical safety advice", "importance": "high"}},
  {{"category": "Money", "tip": "Money-saving or currency tip", "importance": "high"}},
  {{"category": "Transportation", "tip": "How to get around", "importance": "medium"}},
  {{"category": "Culture", "tip": "Cultural etiquette tip", "importance": "medium"}},
  {{"category": "Food", "tip": "Dining or food tip", "importance": "medium"}},
  {{"category": "General", "tip": "General travel advice", "importance": "medium"}}
]

Rules:
- Include at least 6 tips across different categories
- Tips must be specific and actionable
- Importance must be "high", "medium", or "low"
- Categories must be one of: Safety, Money, Transportation, Culture, Food, General, Connectivity, Shopping, Health"""

    def _build_emergency_prompt(self, destination: str) -> str:
        return f"""You are a travel safety expert. Generate emergency contacts for a traveler in {destination}.

You MUST respond with ONLY valid JSON. No explanations, no markdown, no text outside the JSON.
The JSON must be an array of objects with this exact structure:
[
  {{"service": "Police", "number": "112", "description": "Emergency police services"}},
  {{"service": "Fire", "number": "112", "description": "Fire department"}},
  {{"service": "Ambulance", "number": "112", "description": "Medical emergency"}},
  {{"service": "Tourist Helpline", "number": "12345", "description": "Tourist assistance"}}
]

Rules:
- Include at least 4 emergency services
- Use the actual emergency numbers for {destination} if you know them
- If unsure, use 112 (international emergency number)
- Each entry must have service, number, and description fields
- Include Police, Fire, and Ambulance at minimum"""


gemini_service = GeminiService()
