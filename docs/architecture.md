# TravelGenie Architecture Diagrams

## System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        UI[Streamlit Frontend<br/>:8501]
    end

    subgraph "API Layer"
        FAST[FastAPI Backend<br/>:8000]
        SEC[Security Middleware]
        RATE[Rate Limiter]
        VALID[Input Validator]
        GUARD[Prompt Guard]
    end

    subgraph "Agent System"
        PA[Planner Agent<br/>Orchestrator]
        IA[Itinerary Agent]
        BA[Budget Agent]
        WA[Weather Agent]
        RA[Recommendation Agent]
    end

    subgraph "MCP Server"
        MCP[FastMCP Server]
        T1[search_places]
        T2[get_weather]
        T3[currency_conversion]
        T4[hotel_lookup]
        T5[restaurant_lookup]
        T6[get_local_tips]
    end

    subgraph "External APIs"
        GEM[Google Gemini 2.0 Flash]
        OSM[OpenStreetMap]
        MET[Open-Meteo]
        ER[ExchangeRate API]
        RC[REST Countries]
    end

    subgraph "Data Layer"
        CACHE[In-Memory Cache]
        LOG[Structured Logging]
    end

    UI -->|HTTP POST| FAST
    FAST --> SEC
    SEC --> RATE
    SEC --> VALID
    SEC --> GUARD
    FAST --> PA

    PA --> WA
    PA --> RA
    PA --> IA
    PA --> BA

    WA --> MCP
    RA --> MCP
    IA --> GEM
    BA --> GEM

    MCP --> T1 & T2 & T3 & T4 & T5 & T6
    T1 --> OSM
    T2 --> MET
    T3 --> ER
    T4 --> OSM
    T5 --> OSM
    T6 --> RC

    FAST --> CACHE
    FAST --> LOG
```

## Agent Workflow

```mermaid
stateDiagram-v2
    [*] --> ReceiveRequest

    ReceiveRequest --> ValidateInput
    ValidateInput --> RejectRequest: Invalid
    ValidateInput --> CheckSecurity: Valid

    CheckSecurity --> RejectRequest: Injection Detected
    CheckSecurity --> CreateExecutionPlan: Safe

    CreateExecutionPlan --> ExecuteWeatherAgent
    ExecuteWeatherAgent --> ExecuteRecommendationAgent

    ExecuteRecommendationAgent --> ExecuteItineraryAgent

    ExecuteItineraryAgent --> ExecuteBudgetAgent

    ExecuteBudgetAgent --> AssembleFinalPlan

    AssembleFinalPlan --> CacheResult
    CacheResult --> ReturnResponse

    RejectRequest --> ReturnError
    ReturnError --> [*]
    ReturnResponse --> [*]
```

## MCP Communication Flow

```mermaid
sequenceDiagram
    participant Agent
    participant MCP as MCP Client
    participant Server as MCP Server
    participant API as External API

    Agent->>MCP: Call tool(destination, params)
    MCP->>Server: Tool invocation
    Server->>Server: Validate parameters

    alt search_places
        Server->>API: Nominatim Geocoding
        API-->>Server: Coordinates
        Server->>API: Overpass Query
        API-->>Server: Places data
    else get_weather
        Server->>API: Nominatim Geocoding
        API-->>Server: Coordinates
        Server->>API: Open-Meteo Forecast
        API-->>Server: Weather data
    else currency_conversion
        Server->>API: ExchangeRate API
        API-->>Server: Exchange rates
    end

    Server-->>MCP: Tool result
    MCP-->>Agent: Structured response
```

## Request Processing Pipeline

```mermaid
flowchart LR
    A[User Input] --> B[Validation]
    B --> C{Valid?}
    C -->|No| D[Return Error]
    C -->|Yes| E[Security Check]
    E --> F{Injection?}
    F -->|Yes| G[Block Request]
    F -->|No| H[Rate Check]
    H --> I{Limited?}
    I -->|Yes| J[Return 429]
    I -->|No| K[Route to Agent]
    K --> L[Generate Response]
    L --> M[Cache Result]
    M --> N[Return JSON]
```

## Deployment Architecture

```mermaid
graph TB
    subgraph "Render.com / Railway"
        subgraph "Backend Service"
            BE[FastAPI<br/>Python 3.11]
            ENV[Environment<br/>Variables]
        end

        subgraph "Frontend Service"
            FE[Streamlit<br/>Python 3.11]
        end

        subgraph "External Services"
            GEM[Google<br/>Gemini API]
            APIs[Free APIs<br/>OSM, Open-Meteo]
        end
    end

    User --> FE
    FE -->|HTTP| BE
    BE --> GEM
    BE --> APIs
    ENV --> BE
```

## Data Model

```mermaid
classDiagram
    class TravelRequest {
        +str destination
        +float budget
        +int num_days
        +int num_travelers
        +TravelPreferences preferences
    }

    class TravelPreferences {
        +List~str~ interests
        +List~str~ food_preferences
        +TransportType transportation
        +AccommodationType accommodation
        +str special_requirements
    }

    class Itinerary {
        +str destination
        +int num_days
        +float total_budget
        +List~DayPlan~ daily_plans
        +BudgetBreakdown budget_breakdown
        +PackingChecklist packing_checklist
    }

    class DayPlan {
        +int day_number
        +str theme
        +List~Activity~ activities
        +WeatherInfo weather
    }

    class Activity {
        +str time
        +str title
        +str description
        +float estimated_cost
        +float duration_hours
    }

    TravelRequest --> TravelPreferences
    Itinerary --> DayPlan
    DayPlan --> Activity
```
