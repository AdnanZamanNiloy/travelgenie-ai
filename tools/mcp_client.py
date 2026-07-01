import httpx
import asyncio
import structlog
from typing import Dict, Any, Optional

logger = structlog.get_logger(__name__)


class MCPClient:
    """Client for communicating with the TravelGenie MCP server.

    Provides direct HTTP-based access to MCP tools as a fallback
    when the stdio transport is not available.
    """

    def __init__(self) -> None:
        self._session: Optional[httpx.AsyncClient] = None

    async def _get_session(self) -> httpx.AsyncClient:
        if self._session is None or self._session.is_closed:
            self._session = httpx.AsyncClient(timeout=60.0)
        return self._session

    async def search_places(self, destination: str, category: str = "attractions") -> Dict[str, Any]:
        """Search for places using OpenStreetMap."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                geo_url = "https://nominatim.openstreetmap.org/search"
                geo_params = {"q": destination, "format": "json", "limit": 1}
                headers = {"User-Agent": "TravelGenie/1.0 (travel-planner)"}

                geo_response = await client.get(geo_url, params=geo_params, headers=headers)
                geo_data = geo_response.json()

                if not geo_data:
                    return {"places": [], "message": f"Location not found: {destination}"}

                lat = float(geo_data[0]["lat"])
                lon = float(geo_data[0]["lon"])

                category_filters = {
                    "attractions": ("tourism", "attraction"),
                    "restaurants": ("amenity", "restaurant"),
                    "hotels": ("tourism", "hotel"),
                    "museums": ("tourism", "museum"),
                    "parks": ("leisure", "park"),
                }

                tag_key, tag_value = category_filters.get(category, ("tourism", "attraction"))

                overpass_url = "https://overpass-api.de/api/interpreter"
                query = f"""
                [out:json][timeout:25];
                (
                  node["{tag_key}"="{tag_value}"](around:5000,{lat},{lon});
                  way["{tag_key}"="{tag_value}"](around:5000,{lat},{lon});
                );
                out center body;
                """

                overpass_response = await client.post(overpass_url, data={"data": query}, headers=headers)
                overpass_data = overpass_response.json()

                places = []
                for element in overpass_data.get("elements", [])[:15]:
                    name = element.get("tags", {}).get("name", "Unknown")
                    place_lat = element.get("lat") or element.get("center", {}).get("lat", lat)
                    place_lon = element.get("lon") or element.get("center", {}).get("lon", lon)

                    places.append({
                        "name": name,
                        "latitude": place_lat,
                        "longitude": place_lon,
                        "category": category,
                        "address": element.get("tags", {}).get("addr:street", ""),
                    })

                return {"places": places, "count": len(places), "destination": destination}

        except Exception as e:
            logger.error("search_places_error", error=str(e))
            return {"places": [], "error": str(e)}

    async def get_weather(self, destination: str, date_str: str = "") -> Dict[str, Any]:
        """Get weather forecast using Open-Meteo."""
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                geo_url = "https://nominatim.openstreetmap.org/search"
                geo_params = {"q": destination, "format": "json", "limit": 1}
                headers = {"User-Agent": "TravelGenie/1.0 (travel-planner)"}

                geo_response = await client.get(geo_url, params=geo_params, headers=headers)
                geo_data = geo_response.json()

                if not geo_data:
                    return {"forecasts": [], "error": f"Location not found: {destination}"}

                lat = float(geo_data[0]["lat"])
                lon = float(geo_data[0]["lon"])

                weather_url = "https://api.open-meteo.com/v1/forecast"
                weather_params = {
                    "latitude": lat,
                    "longitude": lon,
                    "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weathercode,windspeed_10m_max",
                    "timezone": "auto",
                    "forecast_days": 16,
                }

                weather_response = await client.get(weather_url, params=weather_params)
                weather_data = weather_response.json()

                daily = weather_data.get("daily", {})
                dates = daily.get("time", [])

                weather_codes = {
                    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
                    45: "Foggy", 51: "Light drizzle", 61: "Slight rain", 63: "Moderate rain",
                    65: "Heavy rain", 71: "Slight snow", 73: "Moderate snow", 80: "Rain showers",
                    95: "Thunderstorm",
                }

                forecasts = []
                for i, d in enumerate(dates):
                    if date_str and d != date_str:
                        continue

                    code = daily.get("weathercode", [0])[i] if i < len(daily.get("weathercode", [])) else 0
                    forecasts.append({
                        "date": d,
                        "temperature_high": daily.get("temperature_2m_max", [0])[i] if i < len(daily.get("temperature_2m_max", [])) else 0,
                        "temperature_low": daily.get("temperature_2m_min", [0])[i] if i < len(daily.get("temperature_2m_min", [])) else 0,
                        "description": weather_codes.get(code, "Unknown"),
                        "precipitation_chance": int(daily.get("precipitation_probability_max", [0])[i]) if i < len(daily.get("precipitation_probability_max", [])) else 0,
                    })

                return {"forecasts": forecasts, "destination": destination}

        except Exception as e:
            logger.error("get_weather_error", error=str(e))
            return {"forecasts": [], "error": str(e)}

    async def currency_conversion(
        self, amount: float, from_currency: str = "USD", to_currency: str = "EUR"
    ) -> Dict[str, Any]:
        """Convert currency using free ExchangeRate API."""
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                url = f"https://open.er-api.com/v6/latest/{from_currency.upper()}"
                response = await client.get(url)
                data = response.json()

                if data.get("result") != "success":
                    return {"error": "Currency conversion failed"}

                rates = data.get("rates", {})
                rate = rates.get(to_currency.upper())

                if not rate:
                    return {"error": f"Currency {to_currency} not found"}

                return {
                    "original_amount": amount,
                    "from_currency": from_currency.upper(),
                    "to_currency": to_currency.upper(),
                    "converted_amount": round(amount * rate, 2),
                    "exchange_rate": rate,
                }

        except Exception as e:
            logger.error("currency_conversion_error", error=str(e))
            return {"error": str(e)}

    async def hotel_lookup(self, destination: str, budget_level: str = "mid_range") -> Dict[str, Any]:
        """Look up hotels using OpenStreetMap."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                geo_url = "https://nominatim.openstreetmap.org/search"
                geo_params = {"q": destination, "format": "json", "limit": 1}
                headers = {"User-Agent": "TravelGenie/1.0 (travel-planner)"}

                geo_response = await client.get(geo_url, params=geo_params, headers=headers)
                geo_data = geo_response.json()

                if not geo_data:
                    return {"hotels": [], "error": f"Location not found: {destination}"}

                lat = float(geo_data[0]["lat"])
                lon = float(geo_data[0]["lon"])

                overpass_url = "https://overpass-api.de/api/interpreter"
                query = f"""
                [out:json][timeout:25];
                (
                  node["tourism"="hotel"](around:10000,{lat},{lon});
                  way["tourism"="hotel"](around:10000,{lat},{lon});
                );
                out center body;
                """

                overpass_response = await client.post(overpass_url, data={"data": query}, headers=headers)
                overpass_data = overpass_response.json()

                hotels = []
                for element in overpass_data.get("elements", [])[:10]:
                    name = element.get("tags", {}).get("name", "Unknown Hotel")
                    hotel_lat = element.get("lat") or element.get("center", {}).get("lat", lat)
                    hotel_lon = element.get("lon") or element.get("center", {}).get("lon", lon)

                    hotels.append({
                        "name": name,
                        "latitude": hotel_lat,
                        "longitude": hotel_lon,
                        "stars": element.get("tags", {}).get("stars", ""),
                        "phone": element.get("tags", {}).get("phone", ""),
                        "address": element.get("tags", {}).get("addr:street", ""),
                        "budget_level": budget_level,
                    })

                return {"hotels": hotels, "count": len(hotels), "destination": destination}

        except Exception as e:
            logger.error("hotel_lookup_error", error=str(e))
            return {"hotels": [], "error": str(e)}

    async def restaurant_lookup(self, destination: str, cuisine: str = "local") -> Dict[str, Any]:
        """Look up restaurants using OpenStreetMap."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                geo_url = "https://nominatim.openstreetmap.org/search"
                geo_params = {"q": destination, "format": "json", "limit": 1}
                headers = {"User-Agent": "TravelGenie/1.0 (travel-planner)"}

                geo_response = await client.get(geo_url, params=geo_params, headers=headers)
                geo_data = geo_response.json()

                if not geo_data:
                    return {"restaurants": [], "error": f"Location not found: {destination}"}

                lat = float(geo_data[0]["lat"])
                lon = float(geo_data[0]["lon"])

                overpass_url = "https://overpass-api.de/api/interpreter"
                query = f"""
                [out:json][timeout:25];
                (
                  node["amenity"="restaurant"](around:8000,{lat},{lon});
                );
                out body;
                """

                overpass_response = await client.post(overpass_url, data={"data": query}, headers=headers)
                overpass_data = overpass_response.json()

                restaurants = []
                for element in overpass_data.get("elements", [])[:15]:
                    name = element.get("tags", {}).get("name", "Unknown Restaurant")
                    r_cuisine = element.get("tags", {}).get("cuisine", "local")

                    if cuisine != "local" and cuisine.lower() not in r_cuisine.lower():
                        continue

                    restaurants.append({
                        "name": name,
                        "cuisine": r_cuisine,
                        "latitude": element.get("lat", 0),
                        "longitude": element.get("lon", 0),
                        "address": element.get("tags", {}).get("addr:street", ""),
                    })

                return {"restaurants": restaurants, "count": len(restaurants), "destination": destination}

        except Exception as e:
            logger.error("restaurant_lookup_error", error=str(e))
            return {"restaurants": [], "error": str(e)}

    async def get_local_tips(self, destination: str) -> Dict[str, Any]:
        """Get local tips using REST Countries API."""
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                url = f"https://restcountries.com/v3.1/name/{destination}?fields=name,capital,region,languages,currencies,driving_side"
                response = await client.get(url)
                countries = response.json()

                if isinstance(countries, list) and len(countries) > 0:
                    country = countries[0]
                    currencies = country.get("currencies", {})
                    currency_info = ""
                    for code, info in currencies.items():
                        currency_info = f"{info.get('name', 'Unknown')} ({code})"

                    return {
                        "country": country.get("name", {}).get("common", destination),
                        "capital": country.get("capital", ["Unknown"])[0] if country.get("capital") else "Unknown",
                        "languages": list(country.get("languages", {}).values()),
                        "currency": currency_info,
                        "driving_side": country.get("driving_side", "right"),
                        "cultural_tips": [
                            f"The official language is {', '.join(list(country.get('languages', {}).values())[:2])}",
                            f"Currency: {currency_info}",
                            f"Driving side: {country.get('driving_side', 'right')}",
                            "Learn basic local greetings",
                            "Respect local customs and dress codes",
                        ],
                    }

                return {"country": destination, "cultural_tips": ["Research local customs before traveling"]}

        except Exception as e:
            logger.error("get_local_tips_error", error=str(e))
            return {"country": destination, "cultural_tips": [], "error": str(e)}

    async def close(self) -> None:
        if self._session and not self._session.is_closed:
            await self._session.aclose()


mcp_client = MCPClient()
