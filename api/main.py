"""
FastAPI Application for AI Agent
"""
import os
from typing import Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agent.langgraph_agent import create_agent, LangGraphAgent


# Global agent instance
agent: LangGraphAgent = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for FastAPI app"""
    global agent
    
    # Startup
    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
    if not anthropic_api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable is required")
    
    agent = await create_agent(anthropic_api_key)
    print("✓ Agent initialized successfully")
    
    yield
    
    # Shutdown
    print("✓ Shutting down agent")


# Initialize FastAPI app
app = FastAPI(
    title="AI Agent with MCP",
    description="AI Agent using Claude API and MCP integration",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class QueryRequest(BaseModel):
    """Request model for agent query"""
    query: str = Field(..., description="User query to process", min_length=1)


class QueryResponse(BaseModel):
    """Response model for agent query"""
    response: str = Field(..., description="Agent's response")
    success: bool = Field(default=True, description="Whether query was successful")


# Endpoints
@app.get("/")
async def root() -> Dict[str, str]:
    """Root endpoint"""
    return {
        "message": "AI Agent API is running",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check() -> Dict[str, Any]:
    """Health check endpoint"""
    return {
        "status": "healthy",
        "agent_ready": agent is not None
    }


@app.post("/api/v1/agent/query", response_model=QueryResponse)
async def process_query(request: QueryRequest) -> QueryResponse:
    """
    Process user query through the AI agent
    
    Args:
        request: Query request with user's question
        
    Returns:
        Agent's response
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        response = await agent.query(request.query)
        return QueryResponse(response=response, success=True)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@app.get("/api/v1/tools")
async def list_tools() -> Dict[str, Any]:
    """
    List all available tools
    
    Returns:
        Dictionary with custom and MCP tools
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    custom_tools_info = [
        {"name": tool.name, "description": tool.description}
        for tool in agent.custom_tools
    ]
    
    return {
        "custom_tools": custom_tools_info,
        "mcp_tools": agent.mcp_tools_metadata
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
