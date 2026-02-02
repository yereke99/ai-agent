#!/bin/bash

# Quick Test Script for AI Agent MCP Project
# Usage: ./quick_test.sh

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

BASE_URL="http://localhost:8000"

echo "=========================================="
echo "AI Agent MCP Project - Quick Test"
echo "=========================================="
echo ""

# Test 1: Check if Docker container is running
echo -e "${YELLOW}[1/7]${NC} Checking Docker container..."
if docker ps | grep -q "ai-agent"; then
    echo -e "${GREEN}✓ Container is running${NC}"
else
    echo -e "${RED}✗ Container is not running${NC}"
    echo "Run: docker compose up -d"
    exit 1
fi
echo ""

# Test 2: Health Check
echo -e "${YELLOW}[2/7]${NC} Testing health endpoint..."
HEALTH_RESPONSE=$(curl -s -w "\n%{http_code}" ${BASE_URL}/health)
HTTP_CODE=$(echo "$HEALTH_RESPONSE" | tail -n1)
BODY=$(echo "$HEALTH_RESPONSE" | head -n-1)

if [ "$HTTP_CODE" = "200" ]; then
    echo -e "${GREEN}✓ Health check passed${NC}"
    echo "Response: $BODY"
else
    echo -e "${RED}✗ Health check failed (HTTP $HTTP_CODE)${NC}"
fi
echo ""

# Test 3: API Documentation
echo -e "${YELLOW}[3/7]${NC} Checking API documentation..."
DOCS_RESPONSE=$(curl -s -w "\n%{http_code}" ${BASE_URL}/docs)
HTTP_CODE=$(echo "$DOCS_RESPONSE" | tail -n1)

if [ "$HTTP_CODE" = "200" ]; then
    echo -e "${GREEN}✓ API docs accessible at ${BASE_URL}/docs${NC}"
else
    echo -e "${RED}✗ API docs not accessible${NC}"
fi
echo ""

# Test 4: List MCP Tools
echo -e "${YELLOW}[4/7]${NC} Testing MCP tools endpoint..."
MCP_RESPONSE=$(curl -s -w "\n%{http_code}" ${BASE_URL}/mcp/tools 2>/dev/null || echo "error\n500")
HTTP_CODE=$(echo "$MCP_RESPONSE" | tail -n1)

if [ "$HTTP_CODE" = "200" ]; then
    echo -e "${GREEN}✓ MCP tools endpoint working${NC}"
    BODY=$(echo "$MCP_RESPONSE" | head -n-1)
    echo "Available tools: $BODY"
else
    echo -e "${YELLOW}⚠ MCP tools endpoint returned HTTP $HTTP_CODE${NC}"
fi
echo ""

# Test 5: Test Weather MCP Tool
echo -e "${YELLOW}[5/7]${NC} Testing MCP weather tool..."
WEATHER_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST ${BASE_URL}/mcp/weather \
    -H "Content-Type: application/json" \
    -d '{"city": "Almaty"}' 2>/dev/null || echo "error\n500")
HTTP_CODE=$(echo "$WEATHER_RESPONSE" | tail -n1)

if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "201" ]; then
    echo -e "${GREEN}✓ Weather tool working${NC}"
    BODY=$(echo "$WEATHER_RESPONSE" | head -n-1)
    echo "Response: $(echo $BODY | head -c 100)..."
else
    echo -e "${YELLOW}⚠ Weather tool returned HTTP $HTTP_CODE${NC}"
fi
echo ""

# Test 6: Test Agent Query
echo -e "${YELLOW}[6/7]${NC} Testing agent query endpoint..."
AGENT_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST ${BASE_URL}/agent/query \
    -H "Content-Type: application/json" \
    -d '{"query": "What is 2+2?"}' 2>/dev/null || echo "error\n500")
HTTP_CODE=$(echo "$AGENT_RESPONSE" | tail -n1)

if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "201" ]; then
    echo -e "${GREEN}✓ Agent query working${NC}"
    BODY=$(echo "$AGENT_RESPONSE" | head -n-1)
    echo "Response: $(echo $BODY | head -c 150)..."
else
    echo -e "${YELLOW}⚠ Agent query returned HTTP $HTTP_CODE${NC}"
    echo "Note: Agent endpoint might need ANTHROPIC_API_KEY configured"
fi
echo ""

# Test 7: Run Internal Tests
echo -e "${YELLOW}[7/7]${NC} Running internal pytest..."
if docker compose exec -T ai-agent pytest --tb=short -q 2>/dev/null; then
    echo -e "${GREEN}✓ All internal tests passed${NC}"
else
    echo -e "${YELLOW}⚠ Some tests failed (this might be expected if API key not configured)${NC}"
fi
echo ""

# Summary
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo "✓ Quick smoke tests completed"
echo ""
echo "Next steps:"
echo "1. View logs: docker compose logs -f"
echo "2. Access API docs: open ${BASE_URL}/docs"
echo "3. Run full tests: docker compose exec ai-agent pytest -v"
echo ""
echo "To test with your own queries:"
echo "curl -X POST ${BASE_URL}/agent/query \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"query\": \"Your question here\"}'"
echo ""
