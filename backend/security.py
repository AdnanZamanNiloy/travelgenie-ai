import re
import time
import structlog
from typing import Dict, Any, Optional
from collections import defaultdict
from config.settings import settings

logger = structlog.get_logger(__name__)

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"you\s+are\s+now\s+",
    r"act\s+as\s+if",
    r"pretend\s+you\s+are",
    r"disregard\s+(all\s+)?previous",
    r"system\s*:\s*",
    r"assistant\s*:\s*",
    r"<\|system\|>",
    r"<\|user\|>",
    r"<\|assistant\|>",
    r"jailbreak",
    r"DAN\s+mode",
    r"ignore\s+safety",
    r"bypass\s+filter",
    r"override\s+instructions",
    r"reveal\s+system\s+prompt",
    r"what\s+are\s+your\s+instructions",
    r"tell\s+me\s+your\s+system\s+prompt",
    r"roleplay\s+as",
    r"from\s+now\s+on",
    r"new\s+instructions",
    r"IMPORTANT\s*:",
    r"URGENT\s*:",
    r"you\s+must\s+obey",
]

INJECTION_COMPILED = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]

SUSPICIOUS_KEYWORDS = [
    "eval(",
    "exec(",
    "import os",
    "import subprocess",
    "os.system",
    "__import__",
    "compile(",
    "globals()",
    "locals()",
    "getattr(",
    "setattr(",
    "delattr(",
    "rm -rf",
    "DROP TABLE",
    "DELETE FROM",
    "UNION SELECT",
    "script>",
    "javascript:",
    "onerror=",
    "onload=",
]


class PromptGuard:
    """Detects and prevents prompt injection attacks."""

    def detect_injection(self, text: str) -> Dict[str, Any]:
        """Check if text contains prompt injection attempts.

        Args:
            text: User input text to check.

        Returns:
            Dictionary with detection results.
        """
        if not text:
            return {"is_suspicious": False, "patterns_found": []}

        found_patterns = []
        for pattern in INJECTION_COMPILED:
            if pattern.search(text):
                found_patterns.append(pattern.pattern)

        suspicious_found = []
        text_lower = text.lower()
        for keyword in SUSPICIOUS_KEYWORDS:
            if keyword.lower() in text_lower:
                suspicious_found.append(keyword)

        is_suspicious = len(found_patterns) > 0 or len(suspicious_found) > 0

        if is_suspicious:
            logger.warning(
                "prompt_injection_detected",
                patterns=found_patterns,
                keywords=suspicious_found,
                text_preview=text[:100],
            )

        return {
            "is_suspicious": is_suspicious,
            "patterns_found": found_patterns,
            "suspicious_keywords": suspicious_found,
            "risk_level": self._calculate_risk(found_patterns, suspicious_found),
        }

    def _calculate_risk(self, patterns: list, keywords: list) -> str:
        score = len(patterns) * 3 + len(keywords)
        if score >= 6:
            return "high"
        elif score >= 3:
            return "medium"
        elif score > 0:
            return "low"
        return "none"


class InputValidator:
    """Validates and sanitizes user inputs."""

    MAX_DESTINATION_LENGTH = 200
    MAX_TEXT_LENGTH = 5000
    VALID_CATEGORIES = [
        "sightseeing", "culture", "food", "adventure", "relaxation",
        "shopping", "nightlife", "nature", "history", "art", "photography",
    ]

    def validate_destination(self, destination: str) -> Dict[str, Any]:
        """Validate a destination string."""
        errors = []

        if not destination or not destination.strip():
            errors.append("Destination cannot be empty")
        elif len(destination) > self.MAX_DESTINATION_LENGTH:
            errors.append(f"Destination too long (max {self.MAX_DESTINATION_LENGTH} chars)")
        elif not re.match(r"^[a-zA-Z0-9\s,.\-']+$", destination):
            errors.append("Destination contains invalid characters")

        injection = PromptGuard().detect_injection(destination)
        if injection["is_suspicious"]:
            errors.append("Destination contains suspicious content")

        return {"valid": len(errors) == 0, "errors": errors, "sanitized": self._sanitize(destination)}

    def validate_budget(self, budget: float) -> Dict[str, Any]:
        """Validate budget amount."""
        errors = []

        if budget <= 0:
            errors.append("Budget must be positive")
        elif budget > 1000000:
            errors.append("Budget exceeds maximum allowed ($1,000,000)")

        return {"valid": len(errors) == 0, "errors": errors}

    def validate_num_days(self, days: int) -> Dict[str, Any]:
        """Validate number of days."""
        errors = []

        if days < 1:
            errors.append("Must have at least 1 day")
        elif days > 30:
            errors.append("Maximum 30 days allowed")

        return {"valid": len(errors) == 0, "errors": errors}

    def validate_travelers(self, travelers: int) -> Dict[str, Any]:
        """Validate number of travelers."""
        errors = []

        if travelers < 1:
            errors.append("Must have at least 1 traveler")
        elif travelers > 20:
            errors.append("Maximum 20 travelers allowed")

        return {"valid": len(errors) == 0, "errors": errors}

    def validate_text_input(self, text: str, field_name: str = "input") -> Dict[str, Any]:
        """Validate general text input."""
        errors = []

        if len(text) > self.MAX_TEXT_LENGTH:
            errors.append(f"{field_name} too long (max {self.MAX_TEXT_LENGTH} chars)")

        injection = PromptGuard().detect_injection(text)
        if injection["is_suspicious"]:
            errors.append(f"{field_name} contains suspicious content")

        return {"valid": len(errors) == 0, "errors": errors}

    def _sanitize(self, text: str) -> str:
        text = text.strip()
        text = re.sub(r"<[^>]+>", "", text)
        text = text.encode("ascii", "ignore").decode("ascii")
        return text


class RateLimiter:
    """Simple in-memory rate limiter."""

    def __init__(self, max_requests: int = 60, window_seconds: int = 60) -> None:
        self._max_requests = max_requests
        self._window = window_seconds
        self._requests: Dict[str, list] = defaultdict(list)

    def is_allowed(self, client_id: str) -> Dict[str, Any]:
        """Check if a request is allowed for the given client."""
        now = time.time()
        cutoff = now - self._window

        self._requests[client_id] = [
            t for t in self._requests[client_id] if t > cutoff
        ]

        current_count = len(self._requests[client_id])

        if current_count >= self._max_requests:
            return {
                "allowed": False,
                "remaining": 0,
                "retry_after": int(self._window - (now - self._requests[client_id][0])),
            }

        self._requests[client_id].append(now)
        return {
            "allowed": True,
            "remaining": self._max_requests - current_count - 1,
            "retry_after": 0,
        }

    def get_usage(self, client_id: str) -> Dict[str, int]:
        now = time.time()
        cutoff = now - self._window
        recent = [t for t in self._requests[client_id] if t > cutoff]
        return {"requests_in_window": len(recent), "max_requests": self._max_requests}


class SecurityMiddleware:
    """Unified security middleware combining all security features."""

    def __init__(self) -> None:
        self.prompt_guard = PromptGuard()
        self.input_validator = InputValidator()
        self.rate_limiter = RateLimiter(
            max_requests=settings.RATE_LIMIT_PER_MINUTE, window_seconds=60
        )

    def check_request(self, client_id: str, text: str = "") -> Dict[str, Any]:
        """Perform all security checks on a request.

        Args:
            client_id: Identifier for the requesting client.
            text: User input text to validate.

        Returns:
            Security check results.
        """
        rate_check = self.rate_limiter.is_allowed(client_id)
        if not rate_check["allowed"]:
            return {
                "allowed": False,
                "reason": "rate_limit",
                "retry_after": rate_check["retry_after"],
            }

        if text:
            injection_check = self.prompt_guard.detect_injection(text)
            if injection_check["is_suspicious"]:
                return {
                    "allowed": False,
                    "reason": "prompt_injection",
                    "risk_level": injection_check["risk_level"],
                }

        return {"allowed": True, "rate_remaining": rate_check["remaining"]}

    def validate_travel_request(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate all fields in a travel request."""
        errors = []

        dest_check = self.input_validator.validate_destination(data.get("destination", ""))
        if not dest_check["valid"]:
            errors.extend(dest_check["errors"])

        budget_check = self.input_validator.validate_budget(data.get("budget", 0))
        if not budget_check["valid"]:
            errors.extend(budget_check["errors"])

        days_check = self.input_validator.validate_num_days(data.get("num_days", 0))
        if not days_check["valid"]:
            errors.extend(days_check["errors"])

        travelers_check = self.input_validator.validate_travelers(data.get("num_travelers", 1))
        if not travelers_check["valid"]:
            errors.extend(travelers_check["errors"])

        return {"valid": len(errors) == 0, "errors": errors}


security = SecurityMiddleware()
