"""
Example test queries to demonstrate the agent's capabilities
Run this after starting the server to test all features
"""
import requests
import json
from time import sleep

BASE_URL = "http://localhost:8000"


def test_query(query: str):
    """Send a query to the agent and print the response"""
    print(f"\n{'='*60}")
    print(f"Query: {query}")
    print(f"{'='*60}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/agent/query",
            json={"query": query},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"Response: {result['response']}")
            print(f"Success: {result['success']}")
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Exception: {str(e)}")
    
    sleep(1)  # Small delay between requests


def main():
    """Run all example queries"""
    
    print("\n🚀 Testing AI Agent with MCP Integration\n")
    
    # Check if server is running
    try:
        health = requests.get(f"{BASE_URL}/health")
        if health.status_code != 200:
            print("❌ Server is not running. Please start it first:")
            print("   docker-compose up")
            print("   or")
            print("   python -m uvicorn api.main:app --reload")
            return
        print("✅ Server is running\n")
    except:
        print("❌ Cannot connect to server at", BASE_URL)
        return
    
    # Test queries
    queries = [
        # MCP Tools
        "Покажи все продукты в категории Электроника",
        "Какая средняя цена продуктов?",
        "Найди продукт с ID 1",
        "Добавь новый продукт: Мышка, цена 1500, категория Электроника",
        
        # Custom Tools
        "Посчитай скидку 15% на товар с ценой 50000",
        "Вычисли 25 * 3 + 10",
        
        # Combined
        "Покажи статистику по всем продуктам",
        "Сколько товаров в наличии?",
    ]
    
    for query in queries:
        test_query(query)
    
    print("\n" + "="*60)
    print("✅ All tests completed!")
    print("="*60)
    
    # Show available tools
    print("\n📋 Available Tools:")
    try:
        tools_response = requests.get(f"{BASE_URL}/api/v1/tools")
        tools = tools_response.json()
        
        print("\nCustom Tools:")
        for tool in tools.get('custom_tools', []):
            print(f"  - {tool['name']}: {tool['description']}")
        
        print("\nMCP Tools:")
        for tool in tools.get('mcp_tools', []):
            print(f"  - {tool['name']}: {tool['description']}")
    except Exception as e:
        print(f"Error fetching tools: {e}")


if __name__ == "__main__":
    main()
