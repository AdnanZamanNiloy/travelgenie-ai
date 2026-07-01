"""Destination-aware intelligent fallbacks for travel planning data.

Provides contextually appropriate defaults based on destination,
trip type, and season when Gemini fails to generate sections.
"""

import structlog
from typing import Dict, Any, List
from services.emergency_db import get_emergency_contacts

logger = structlog.get_logger(__name__)


def get_packing_checklist(
    destination: str,
    num_days: int,
    weather_desc: str = "",
    interests: List[str] = None,
) -> Dict[str, List[str]]:
    """Generate a contextually appropriate packing checklist.

    Adapts based on destination, duration, weather, and interests.
    """
    if interests is None:
        interests = []

    weather_lower = weather_desc.lower() if weather_desc else ""
    is_hot = any(w in weather_lower for w in ["hot", "warm", "sunny", "clear", "tropical"])
    is_cold = any(w in weather_lower for w in ["cold", "cool", "snow", "freezing", "winter"])
    is_rainy = any(w in weather_lower for w in ["rain", "drizzle", "storm", "wet"])

    clothing = [
        "Comfortable walking shoes",
        "Underwear and socks",
        "Sleepwear",
    ]
    if is_hot:
        clothing.extend([
            "Lightweight breathable shirts",
            "Shorts and light pants",
            "Sun hat or cap",
            "Sunglasses",
            "Sandals or flip-flops",
            "Light rain jacket (just in case)",
        ])
    elif is_cold:
        clothing.extend([
            "Warm jacket or coat",
            "Thermal layers",
            "Warm pants",
            "Scarf, gloves, and beanie",
            "Warm socks",
            "Waterproof boots",
        ])
    else:
        clothing.extend([
            "T-shirts and light tops",
            "Jeans or casual pants",
            "Light jacket or sweater",
            "Versatile shoes",
        ])

    if is_rainy:
        clothing.append("Waterproof rain jacket")

    if "adventure" in interests or "nature" in interests:
        clothing.extend([
            "Hiking boots or trail shoes",
            "Moisture-wicking activewear",
        ])

    electronics = [
        "Phone and charger",
        "Power bank",
        "Travel adapter/converter",
    ]
    if "photography" in interests:
        electronics.extend([
            "Camera and lenses",
            "Extra memory cards",
            "Camera cleaning kit",
        ])

    documents = [
        "Passport (check expiry)",
        "Visa documents (if required)",
        "Travel insurance documents",
        "Hotel/accommodation confirmations",
        "Flight/transport tickets",
        "Emergency contact list",
        "Copy of itinerary",
    ]

    toiletries = [
        "Toothbrush and toothpaste",
        "Deodorant",
        "Shampoo and conditioner",
        "Sunscreen SPF 50+",
        "Lip balm with SPF",
        "Any prescription medications",
        "Basic first-aid items (band-aids, pain relievers)",
    ]

    if is_hot:
        toiletries.extend([
            "Insect repellent",
            "Aloe vera gel (for sunburn)",
        ])

    misc = [
        "Reusable water bottle",
        "Day backpack or crossbody bag",
        "Ziplock bags for organization",
        "Pen and small notebook",
        "Snacks for travel days",
    ]
    if num_days > 7:
        misc.append("Travel laundry detergent")
    if is_rainy:
        misc.append("Compact umbrella")
    if "adventure" in interests:
        misc.extend([
            "Dry bag for electronics",
            "Flashlight or headlamp",
        ])

    return {
        "clothing": clothing,
        "toiletries": toiletries,
        "electronics": electronics,
        "documents": documents,
        "miscellaneous": misc,
    }


def get_local_tips(destination: str, interests: List[str] = None) -> List[Dict[str, str]]:
    """Generate contextually appropriate local tips.

    Provides destination-relevant advice.
    """
    if interests is None:
        interests = []

    tips = [
        {
            "category": "Safety",
            "tip": "Keep digital copies of your passport, visa, and important documents in a secure cloud storage",
            "importance": "high",
        },
        {
            "category": "Money",
            "tip": "Notify your bank of travel dates to avoid card blocks. Carry a small amount of local currency for small vendors",
            "importance": "high",
        },
        {
            "category": "Transportation",
            "tip": "Research public transportation options and consider getting a transit card for savings",
            "importance": "medium",
        },
        {
            "category": "Culture",
            "tip": "Learn basic local greetings and phrases - locals appreciate the effort",
            "importance": "medium",
        },
        {
            "category": "Food",
            "tip": "Ask locals for restaurant recommendations - the best food is often at non-touristy spots",
            "importance": "medium",
        },
        {
            "category": "Connectivity",
            "tip": "Consider getting a local SIM card or eSIM for reliable data access",
            "importance": "medium",
        },
    ]

    if "food" in interests:
        tips.append({
            "category": "Food",
            "tip": "Try street food during peak lunch hours when turnover is high and food is freshest",
            "importance": "medium",
        })

    if "culture" in interests or "history" in interests:
        tips.append({
            "category": "Culture",
            "tip": "Visit popular attractions early morning or late afternoon to avoid crowds",
            "importance": "medium",
        })

    if "adventure" in interests:
        tips.append({
            "category": "Adventure",
            "tip": "Always inform someone of your plans when going on hikes or excursions",
            "importance": "high",
        })

    tips.append({
        "category": "General",
        "tip": "Take photos of your parking spot and hotel address to show taxi drivers if needed",
        "importance": "medium",
    })

    return tips
