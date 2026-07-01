from mcp.server.fastmcp import FastMCP
import httpx
import json
from typing import Optional, Dict, Any, List

mcp_server = FastMCP(
    "TravelGenie Travel Tools",
    description="MCP server providing travel planning tools for TravelGenie concierge agent",
)


@mcp_server.tool()
async def search_places(destination: str, category: str = "attractions") -> Dict[str, Any]:
    """Search for places in a destination using OpenStreetMap Nominatim API.

    Args:
        destination: The city or location to search in.
        category: Category of places (attractions, restaurants, hotels, museums, parks).

    Returns:
        Dictionary with list of places found.
    """
    category_filters = {
        "attractions": ["tourism", "attraction"],
        "restaurants": ["amenity", "restaurant"],
        "hotels": ["tourism", "hotel"],
        "museums": ["tourism", "museum"],
        "parks": ["leisure", "park"],
    }

    tags = category_filters.get(category, ["tourism", "attraction"])

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            geo_url = "https://nominatim.openstreetmap.org/search"
            geo_params = {"q": destination, "format": "json", "limit": 1}
            headers = {"User-Agent": "TravelGenie/1.0 (travel-planner)"}

            geo_response = await client.get(geo_url, params=geo_params, headers=headers)
            geo_data = geo_response.json()

            if not geo_data:
                return {"places": [], "message": f"Could not find location: {destination}"}

            lat = float(geo_data[0]["lat"])
            lon = float(geo_data[0]["lon"])

            overpass_url = "https://overpass-api.de/api/interpreter"
            query = f"""
            [out:json][timeout:25];
            (
              node["{tags[0]}"="{tags[1]}"](around:5000,{lat},{lon});
              way["{tags[0]}"="{tags[1]}"](around:5000,{lat},{lon});
            );
            out center body;
            """

            overpass_response = await client.post(
                overpass_url, data={"data": query}, headers=headers
            )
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
                    "website": element.get("tags", {}).get("website", ""),
                    "phone": element.get("tags", {}).get("phone", ""),
                })

            return {"places": places, "count": len(places), "destination": destination}

        except Exception as e:
            return {"places": [], "error": str(e), "destination": destination}


@mcp_server.tool()
async def get_weather(destination: str, date_str: str = "") -> Dict[str, Any]:
    """Get weather forecast for a destination using Open-Meteo API.

    Args:
        destination: The city or location to get weather for.
        date_str: Specific date (YYYY-MM-DD) or empty for current forecast.

    Returns:
        Dictionary with weather information.
    """
    async with httpx.AsyncClient(timeout=20.0) as client:
        try:
            geo_url = "https://nominatim.openstreetmap.org/search"
            geo_params = {"q": destination, "format": "json", "limit": 1}
            headers = {"User-Agent": "TravelGenie/1.0 (travel-planner)"}

            geo_response = await client.get(geo_url, params=geo_params, headers=headers)
            geo_data = geo_response.json()

            if not geo_data:
                return {"weather": None, "error": f"Location not found: {destination}"}

            lat = float(geo_data[0]["lat"])
            lon = float(geo_data[0]["lon"])

            weather_url = "https://api.open-meteo.com/v1/forecast"
            weather_params = {
                "latitude": lat,
                "longitude": lon,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weathercode,windspeed_10m_max,relative_humidity_2m_mean",
                "timezone": "auto",
                "forecast_days": 16,
            }

            weather_response = await client.get(weather_url, params=weather_params)
            weather_data = weather_response.json()

            daily = weather_data.get("daily", {})
            dates = daily.get("time", [])

            forecasts = []
            for i, d in enumerate(dates):
                if date_str and d != date_str:
                    continue

                weather_code = daily.get("weathercode", [0])[i] if i < len(daily.get("weathercode", [])) else 0
                description = _weather_code_to_description(weather_code)

                forecasts.append({
                    "date": d,
                    "temperature_high": daily.get("temperature_2m_max", [0])[i],
                    "temperature_low": daily.get("temperature_2m_min", [0])[i],
                    "description": description,
                    "humidity": int(daily.get("relative_humidity_2m_mean", [50])[i]) if i < len(daily.get("relative_humidity_2m_mean", [])) else 50,
                    "precipitation_chance": int(daily.get("precipitation_probability_max", [0])[i]) if i < len(daily.get("precipitation_probability_max", [])) else 0,
                    "wind_speed": daily.get("windspeed_10m_max", [0])[i] if i < len(daily.get("windspeed_10m_max", [])) else 0,
                })

            return {"forecasts": forecasts, "destination": destination, "count": len(forecasts)}

        except Exception as e:
            return {"forecasts": [], "error": str(e), "destination": destination}


def _weather_code_to_description(code: int) -> str:
    """Convert WMO weather code to human-readable description."""
    descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }
    return descriptions.get(code, "Unknown")


@mcp_server.tool()
async def currency_conversion(
    amount: float, from_currency: str = "USD", to_currency: str = "EUR"
) -> Dict[str, Any]:
    """Convert currency using free ExchangeRate API.

    Args:
        amount: Amount to convert.
        from_currency: Source currency code (e.g., USD, EUR, GBP).
        to_currency: Target currency code (e.g., EUR, JPY, GBP).

    Returns:
        Dictionary with conversion result.
    """
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            url = f"https://open.er-api.com/v6/latest/{from_currency.upper()}"
            response = await client.get(url)
            data = response.json()

            if data.get("result") != "success":
                return {"error": "Currency conversion failed", "from": from_currency, "to": to_currency}

            rates = data.get("rates", {})
            rate = rates.get(to_currency.upper())

            if not rate:
                return {"error": f"Currency {to_currency} not found", "available": list(rates.keys())[:20]}

            converted = round(amount * rate, 2)

            return {
                "original_amount": amount,
                "from_currency": from_currency.upper(),
                "to_currency": to_currency.upper(),
                "converted_amount": converted,
                "exchange_rate": rate,
            }

        except Exception as e:
            return {"error": str(e), "from": from_currency, "to": to_currency}


@mcp_server.tool()
async def hotel_lookup(destination: str, budget_level: str = "mid_range") -> Dict[str, Any]:
    """Look up hotel information for a destination using OpenStreetMap.

    Args:
        destination: The city or location to search hotels in.
        budget_level: Budget level (budget, mid_range, luxury).

    Returns:
        Dictionary with hotel information.
    """
    budget_tags = {
        "budget": {"tourism": "hostel"},
        "mid_range": {"tourism": "hotel"},
        "luxury": {"tourism": "hotel"},
    }

    tag = budget_tags.get(budget_level, {"tourism": "hotel"})

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            geo_url = "https://nominatim.open-meteo.org/search"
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
                stars = element.get("tags", {}).get("stars", "")
                website = element.get("tags", {}).get("website", "")

                hotels.append({
                    "name": name,
                    "latitude": hotel_lat,
                    "longitude": hotel_lon,
                    "stars": stars,
                    "website": website,
                    "phone": element.get("tags", {}).get("phone", ""),
                    "address": element.get("tags", {}).get("addr:street", ""),
                    "budget_level": budget_level,
                })

            return {"hotels": hotels, "count": len(hotels), "destination": destination}

        except Exception as e:
            return {"hotels": [], "error": str(e), "destination": destination}


@mcp_server.tool()
async def restaurant_lookup(destination: str, cuisine: str = "local") -> Dict[str, Any]:
    """Look up restaurants for a destination using OpenStreetMap.

    Args:
        destination: The city or location to search restaurants in.
        cuisine: Type of cuisine (local, italian, asian, etc.).

    Returns:
        Dictionary with restaurant information.
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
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
              node["amenity"="cafe"](around:8000,{lat},{lon});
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
                    "phone": element.get("tags", {}).get("phone", ""),
                    "website": element.get("tags", {}).get("website", ""),
                    "wheelchair": element.get("tags", {}).get("wheelchair", "unknown"),
                })

            return {"restaurants": restaurants, "count": len(restaurants), "destination": destination}

        except Exception as e:
            return {"restaurants": [], "error": str(e), "destination": destination}


@mcp_server.tool()
async def trip_summary(
    destination: str, days: int, travelers: int, budget: float, highlights: str = ""
) -> Dict[str, Any]:
    """Generate a trip summary with key information.

    Args:
        destination: The travel destination.
        days: Number of travel days.
        travelers: Number of travelers.
        budget: Total budget.
        highlights: Comma-separated list of highlights.

    Returns:
        Dictionary with trip summary.
    """
    highlight_list = [h.strip() for h in highlights.split(",") if h.strip()] if highlights else []

    daily_budget = budget / days if days > 0 else 0
    per_person = budget / travelers if travelers > 0 else budget

    summary = {
        "destination": destination,
        "duration": f"{days} days",
        "travelers": travelers,
        "total_budget": budget,
        "daily_budget": round(daily_budget, 2),
        "per_person_budget": round(per_person, 2),
        "highlights": highlight_list,
        "travel_dates": "Flexible",
        "recommendations": [
            f"Plan for approximately ${daily_budget:.0f} per day",
            "Book accommodations early for better rates",
            "Carry local currency for small vendors",
            "Research local customs and etiquette",
            "Keep emergency contacts handy",
        ],
    }

    return summary


@mcp_server.tool()
async def get_local_tips(destination: str) -> Dict[str, Any]:
    """Get local tips and cultural information for a destination.

    Args:
        destination: The city or country to get tips for.

    Returns:
        Dictionary with local tips and cultural information.
    """
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            url = f"https://restcountries.com/v3.1/name/{destination}?fields=name,capital,region,subregion,languages,currencies,timezones,driving_side"
            response = await client.get(url)
            countries = response.json()

            if isinstance(countries, list) and len(countries) > 0:
                country = countries[0]
                currencies = country.get("currencies", {})
                currency_info = ""
                for code, info in currencies.items():
                    currency_info = f"{info.get('name', 'Unknown')} ({code})"

                tips = {
                    "country": country.get("name", {}).get("common", destination),
                    "capital": country.get("capital", ["Unknown"])[0] if country.get("capital") else "Unknown",
                    "region": country.get("region", "Unknown"),
                    "subregion": country.get("subregion", "Unknown"),
                    "languages": list(country.get("languages", {}).values()),
                    "currency": currency_info,
                    "timezones": country.get("timezones", []),
                    "driving_side": country.get("driving_side", "right"),
                    "cultural_tips": [
                        f"The official language is {', '.join(list(country.get('languages', {}).values())[:2])}",
                        f"Currency: {currency_info}",
                        f"Driving side: {country.get('driving_side', 'right')}",
                        "Learn basic local greetings",
                        "Respect local customs and dress codes",
                        "Carry a copy of your passport",
                    ],
                }
            else:
                tips = {
                    "country": destination,
                    "cultural_tips": [
                        "Research local customs before traveling",
                        "Learn basic phrases in the local language",
                        "Respect local dress codes",
                        "Try local cuisine",
                    ],
                }

            return tips

        except Exception as e:
            return {"destination": destination, "error": str(e), "cultural_tips": []}


def start_mcp_server() -> None:
    """Start the MCP server with stdio transport."""
    mcp_server.run(transport="stdio")


if __name__ == "__main__":
    start_mcp_server()
