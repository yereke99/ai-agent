"""
LangGraph Agent with MCP integration and Claude API
"""
import os
import json
import asyncio
import subprocess
from typing import TypedDict, Annotated, List, Dict, Any
from pathlib import Path

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages

from agent.custom_tools import get_custom_tools


class AgentState(TypedDict):
    """State of the agent"""
    messages: Annotated[list, add_messages]
    mcp_tools: List[Dict[str, Any]]


class MCPClient:
    """Client for communicating with MCP server via stdio"""
    
    def __init__(self, server_script_path: str):
        self.server_script_path = server_script_path
        self.process = None
        
    async def start(self):
        """Start MCP server process"""
        self.process = await asyncio.create_subprocess_exec(
            'python', self.server_script_path,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Call MCP tool via stdio"""
        if not self.process:
            raise RuntimeError("MCP server not started")
        
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        # Send request
        request_json = json.dumps(request) + "\n"
        self.process.stdin.write(request_json.encode())
        await self.process.stdin.drain()
        
        # Read response
        response_line = await self.process.stdout.readline()
        response = json.loads(response_line.decode())
        
        if "error" in response:
            raise Exception(f"MCP Error: {response['error']}")
        
        return response.get("result")
    
    async def stop(self):
        """Stop MCP server process"""
        if self.process:
            self.process.terminate()
            await self.process.wait()


class LangGraphAgent:
    """
    LangGraph agent that uses Claude API and MCP tools
    """
    
    def __init__(self, anthropic_api_key: str, mcp_server_path: str):
        self.anthropic_api_key = anthropic_api_key
        self.mcp_server_path = mcp_server_path
        self.mcp_client = None
        
        # Initialize Claude
        self.llm = ChatAnthropic(
            model="claude-sonnet-4-20250514",
            anthropic_api_key=anthropic_api_key,
            temperature=0
        )
        
        # Get custom tools
        self.custom_tools = get_custom_tools()
        
        # MCP tools will be loaded dynamically
        self.mcp_tools_metadata = [
            {
                "name": "list_products",
                "description": "Get list of all products or filter by category",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "description": "Optional category name to filter products"
                        }
                    }
                }
            },
            {
                "name": "get_product",
                "description": "Get product by ID",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "integer",
                            "description": "Product ID to search for"
                        }
                    },
                    "required": ["product_id"]
                }
            },
            {
                "name": "add_product",
                "description": "Add a new product",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string", "description": "Product name"},
                        "price": {"type": "number", "description": "Product price"},
                        "category": {"type": "string", "description": "Product category"},
                        "in_stock": {"type": "boolean", "description": "Product availability"}
                    },
                    "required": ["name", "price", "category"]
                }
            },
            {
                "name": "get_statistics",
                "description": "Get statistics about products (count, average price, categories)",
                "parameters": {"type": "object", "properties": {}}
            }
        ]
        
        # Bind tools to LLM
        self.llm_with_tools = self.llm.bind_tools(self.custom_tools)
        
        # Build graph
        self.graph = self._build_graph()
        
    def _build_graph(self) -> StateGraph:
        """Build LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Define nodes
        workflow.add_node("agent", self._agent_node)
        workflow.add_node("tools", self._tools_node)
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "continue": "tools",
                "end": END
            }
        )
        
        workflow.add_edge("tools", "agent")
        
        return workflow.compile()
    
    async def _agent_node(self, state: AgentState) -> Dict[str, Any]:
        """Agent node - calls LLM with tools"""
        messages = state["messages"]
        response = await self.llm_with_tools.ainvoke(messages)
        return {"messages": [response]}
    
    async def _tools_node(self, state: AgentState) -> Dict[str, Any]:
        """Tools node - executes tool calls"""
        messages = state["messages"]
        last_message = messages[-1]
        
        tool_messages = []
        
        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            # Check if it's a custom tool or MCP tool
            if tool_name in [t.name for t in self.custom_tools]:
                # Execute custom tool
                tool = next(t for t in self.custom_tools if t.name == tool_name)
                result = await tool.ainvoke(tool_args)
            else:
                # Execute MCP tool
                result = await self._call_mcp_tool(tool_name, tool_args)
            
            tool_messages.append(
                ToolMessage(
                    content=json.dumps(result, ensure_ascii=False),
                    tool_call_id=tool_call["id"]
                )
            )
        
        return {"messages": tool_messages}
    
    async def _call_mcp_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Call MCP tool via subprocess (simplified version)"""
        # For this implementation, we'll use direct import
        # In production, you'd use proper MCP client via stdio
        try:
            from mcp_server.server import (
                list_products, get_product, add_product, get_statistics
            )
            
            tool_map = {
                "list_products": list_products,
                "get_product": get_product,
                "add_product": add_product,
                "get_statistics": get_statistics
            }
            
            if tool_name in tool_map:
                return tool_map[tool_name](**arguments)
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            return {"error": str(e)}
    
    def _should_continue(self, state: AgentState) -> str:
        """Determine if we should continue or end"""
        messages = state["messages"]
        last_message = messages[-1]
        
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "continue"
        return "end"
    
    async def query(self, user_query: str) -> str:
        """
        Process user query through the agent
        
        Args:
            user_query: User's question or request
            
        Returns:
            Agent's response as string
        """
        initial_state = {
            "messages": [HumanMessage(content=user_query)],
            "mcp_tools": self.mcp_tools_metadata
        }
        
        result = await self.graph.ainvoke(initial_state)
        
        # Get final response
        final_message = result["messages"][-1]
        
        if isinstance(final_message, AIMessage):
            return final_message.content
        
        return str(final_message)


async def create_agent(anthropic_api_key: str) -> LangGraphAgent:
    """Factory function to create and initialize agent"""
    mcp_server_path = str(Path(__file__).parent.parent / "mcp_server" / "server.py")
    agent = LangGraphAgent(anthropic_api_key, mcp_server_path)
    return agent
