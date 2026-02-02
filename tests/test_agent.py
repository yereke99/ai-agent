"""
Tests for Agent and Custom Tools
"""
import pytest
from agent.custom_tools import calculator, format_price, format_product_list


def test_calculator_simple():
    """Test simple calculation"""
    result = calculator.invoke({"expression": "2 + 2"})
    assert result == "4"


def test_calculator_complex():
    """Test complex calculation"""
    result = calculator.invoke({"expression": "10 * 0.15"})
    assert result == "1.5"


def test_calculator_with_functions():
    """Test calculation with functions"""
    result = calculator.invoke({"expression": "max(10, 20, 5)"})
    assert result == "20"


def test_calculator_error():
    """Test calculator with invalid expression"""
    result = calculator.invoke({"expression": "invalid"})
    assert "Error" in result


def test_format_price_no_discount():
    """Test price formatting without discount"""
    result = format_price.invoke({"price": 1000, "discount_percent": 0})
    
    assert result["original_price"] == 1000
    assert result["discount_percent"] == 0
    assert result["final_price"] == 1000


def test_format_price_with_discount():
    """Test price formatting with discount"""
    result = format_price.invoke({"price": 1000, "discount_percent": 15})
    
    assert result["original_price"] == 1000
    assert result["discount_percent"] == 15
    assert result["discount_amount"] == 150
    assert result["final_price"] == 850
    assert "850" in result["formatted"]


def test_format_product_list_empty():
    """Test formatting empty product list"""
    result = format_product_list.invoke({"products": []})
    assert result == "Продукты не найдены"


def test_format_product_list_with_products():
    """Test formatting product list"""
    products = [
        {
            "id": 1,
            "name": "Laptop",
            "price": 1000,
            "category": "Electronics",
            "in_stock": True
        },
        {
            "id": 2,
            "name": "Mouse",
            "price": 50,
            "category": "Electronics",
            "in_stock": False
        }
    ]
    
    result = format_product_list.invoke({"products": products})
    
    assert "Laptop" in result
    assert "Mouse" in result
    assert "1000" in result
    assert "50" in result
    assert "✓ В наличии" in result
    assert "✗ Нет в наличии" in result


@pytest.mark.asyncio
async def test_agent_initialization():
    """Test agent can be initialized (requires API key)"""
    # This is a placeholder test - actual test would require API key
    # In real scenario, you'd mock the Claude API
    pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
