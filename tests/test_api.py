"""
Tests for FastAPI Application
"""
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch
from api.main import app


@pytest.fixture
def mock_agent():
    """Mock agent for testing"""
    mock = AsyncMock()
    mock.query = AsyncMock(return_value="Mocked response")
    mock.custom_tools = []
    mock.mcp_tools_metadata = []
    return mock


@pytest.mark.asyncio
async def test_root_endpoint():
    """Test root endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data


@pytest.mark.asyncio
async def test_health_endpoint():
    """Test health check endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data


@pytest.mark.asyncio
async def test_query_endpoint_success(mock_agent):
    """Test successful query endpoint"""
    with patch("api.main.agent", mock_agent):
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/agent/query",
                json={"query": "Test query"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "response" in data


@pytest.mark.asyncio
async def test_query_endpoint_empty_query():
    """Test query endpoint with empty query"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/agent/query",
            json={"query": ""}
        )
        
        assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_list_tools_endpoint(mock_agent):
    """Test list tools endpoint"""
    with patch("api.main.agent", mock_agent):
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/tools")
            
            assert response.status_code == 200
            data = response.json()
            assert "custom_tools" in data
            assert "mcp_tools" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
