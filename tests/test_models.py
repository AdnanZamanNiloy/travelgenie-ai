import pytest
from models.travel import TravelRequest, TravelPreferences


class TestTravelRequest:
    """Tests for TravelRequest model."""

    def test_create_request(self):
        request = TravelRequest(
            destination="Paris",
            budget=2000,
            num_days=5,
        )
        assert request.destination == "Paris"
        assert request.budget == 2000
        assert request.num_days == 5
        assert request.num_travelers == 1

    def test_request_with_preferences(self):
        prefs = TravelPreferences(
            interests=["culture", "food"],
            food_preferences=["local cuisine"],
        )
        request = TravelRequest(
            destination="Tokyo",
            budget=3000,
            num_days=7,
            num_travelers=2,
            preferences=prefs,
        )
        assert request.num_travelers == 2
        assert "culture" in request.preferences.interests

    def test_invalid_budget(self):
        with pytest.raises(Exception):
            TravelRequest(
                destination="Paris",
                budget=-100,
                num_days=5,
            )

    def test_invalid_days(self):
        with pytest.raises(Exception):
            TravelRequest(
                destination="Paris",
                budget=2000,
                num_days=0,
            )

    def test_destination_min_length(self):
        with pytest.raises(Exception):
            TravelRequest(
                destination="A",
                budget=2000,
                num_days=5,
            )
