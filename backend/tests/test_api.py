"""
Test Suite for API Endpoints
"""

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


class TestHealthEndpoints:
    """Test health check endpoints"""
    
    def test_root_endpoint(self, client):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "active"
    
    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestAuthEndpoints:
    """Test authentication endpoints"""
    
    def test_register_endpoint_exists(self, client):
        """Test registration endpoint exists"""
        response = client.post(
            "/api/auth/register",
            json={
                "email": "test@example.com",
                "password": "password123",
                "name": "Test User",
                "phone": "1234567890"
            }
        )
        # Should return 200 or 422 (validation error), but not 404
        assert response.status_code != 404


class TestEmergencyEndpoints:
    """Test emergency endpoints"""
    
    def test_trigger_emergency_endpoint_exists(self, client):
        """Test emergency trigger endpoint exists"""
        response = client.post(
            "/api/emergency/trigger",
            json={
                "user_id": "test_user",
                "latitude": 1.3521,
                "longitude": 103.8198,
                "emergency_type": "sos"
            }
        )
        # Endpoint should exist
        assert response.status_code != 404


class TestJourneyEndpoints:
    """Test journey endpoints"""
    
    def test_start_journey_endpoint_exists(self, client):
        """Test journey start endpoint exists"""
        response = client.post(
            "/api/journey/start",
            json={
                "user_id": "test_user",
                "destination_lat": 1.3521,
                "destination_lng": 103.8198
            }
        )
        # Endpoint should exist
        assert response.status_code != 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
