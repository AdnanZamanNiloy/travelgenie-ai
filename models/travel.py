from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
from datetime import date


class TransportType(str, Enum):
    WALKING = "walking"
    DRIVING = "driving"
    PUBLIC_TRANSPORT = "public_transport"
    BICYCLING = "bicycling"


class AccommodationType(str, Enum):
    BUDGET = "budget"
    MID_RANGE = "mid_range"
    LUXURY = "luxury"
    HOSTEL = "hostel"
    AIRBNB = "airbnb"


class TravelPreferences(BaseModel):
    interests: List[str] = Field(default_factory=lambda: ["sightseeing", "culture", "food"])
    food_preferences: List[str] = Field(default_factory=lambda: ["local cuisine"])
    transportation: TransportType = TransportType.PUBLIC_TRANSPORT
    accommodation: AccommodationType = AccommodationType.MID_RANGE
    special_requirements: str = ""


class TravelRequest(BaseModel):
    destination: str = Field(..., min_length=2, max_length=200, description="Travel destination")
    budget: float = Field(..., gt=0, description="Total budget in USD")
    num_days: int = Field(..., ge=1, le=30, description="Number of travel days")
    travel_dates: Optional[str] = Field(None, description="Preferred travel dates")
    num_travelers: int = Field(default=1, ge=1, le=20, description="Number of travelers")
    preferences: TravelPreferences = Field(default_factory=TravelPreferences)


class WeatherInfo(BaseModel):
    date: str
    temperature_high: float
    temperature_low: float
    description: str
    humidity: int
    precipitation_chance: int
    wind_speed: float


class PlaceInfo(BaseModel):
    name: str
    latitude: float
    longitude: float
    category: str
    rating: Optional[float] = None
    description: str = ""
    opening_hours: Optional[str] = None


class RestaurantInfo(BaseModel):
    name: str
    cuisine: str
    rating: Optional[float] = None
    price_level: Optional[str] = None
    address: str = ""
    latitude: float = 0.0
    longitude: float = 0.0
    description: str = ""


class Activity(BaseModel):
    time: str
    title: str
    description: str
    location: Optional[str] = None
    category: str = "sightseeing"
    estimated_cost: float = 0.0
    duration_hours: float = 1.0
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    tips: str = ""


class DayPlan(BaseModel):
    day_number: int
    date: str
    theme: str
    activities: List[Activity]
    weather: Optional[WeatherInfo] = None
    meals: List[RestaurantInfo] = Field(default_factory=list)
    daily_budget: float = 0.0
    transportation_tips: str = ""


class BudgetBreakdown(BaseModel):
    accommodation: float = 0.0
    transportation: float = 0.0
    food: float = 0.0
    activities: float = 0.0
    shopping: float = 0.0
    emergency: float = 0.0
    total: float = 0.0
    per_person: float = 0.0
    currency: str = "USD"


class PackingChecklist(BaseModel):
    clothing: List[str] = Field(default_factory=list)
    toiletries: List[str] = Field(default_factory=list)
    electronics: List[str] = Field(default_factory=list)
    documents: List[str] = Field(default_factory=list)
    miscellaneous: List[str] = Field(default_factory=list)


class EmergencyContact(BaseModel):
    service: str
    number: str
    description: str = ""


class LocalTip(BaseModel):
    category: str
    tip: str
    importance: str = "medium"


class Itinerary(BaseModel):
    destination: str
    country: str = ""
    num_days: int
    num_travelers: int
    total_budget: float
    daily_plans: List[DayPlan]
    budget_breakdown: BudgetBreakdown
    packing_checklist: PackingChecklist
    emergency_contacts: List[EmergencyContact]
    local_tips: List[LocalTip]
    weather_summary: str = ""
    overview: str = ""


class TripSummary(BaseModel):
    destination: str
    duration: str
    travelers: int
    total_cost: float
    highlights: List[str]
    best_time_to_visit: str = ""
    safety_tips: List[str] = Field(default_factory=list)
