"""
Tests for MCP Server
"""
import pytest
import json
import tempfile
from pathlib import Path
from mcp_server.server import (
    list_products, get_product, add_product, get_statistics,
    load_products, save_products, DATA_FILE
)


@pytest.fixture
def temp_products_file(monkeypatch):
    """Create temporary products file for testing"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_path = Path(f.name)
        initial_data = [
            {
                "id": 1,
                "name": "Test Laptop",
                "price": 1000,
                "category": "Electronics",
                "in_stock": True
            }
        ]
        json.dump(initial_data, f)
    
    # Patch DATA_FILE to use temp file
    monkeypatch.setattr('mcp_server.server.DATA_FILE', temp_path)
    
    yield temp_path
    
    # Cleanup
    temp_path.unlink(missing_ok=True)


def test_list_products(temp_products_file):
    """Test listing all products"""
    products = list_products()
    assert len(products) == 1
    assert products[0]["name"] == "Test Laptop"


def test_list_products_with_category(temp_products_file):
    """Test filtering products by category"""
    products = list_products(category="Electronics")
    assert len(products) == 1
    
    products = list_products(category="NonExistent")
    assert len(products) == 0


def test_get_product(temp_products_file):
    """Test getting product by ID"""
    product = get_product(product_id=1)
    assert product["name"] == "Test Laptop"
    assert product["price"] == 1000


def test_get_product_not_found(temp_products_file):
    """Test getting non-existent product"""
    with pytest.raises(ValueError, match="Product with ID 999 not found"):
        get_product(product_id=999)


def test_add_product(temp_products_file):
    """Test adding a new product"""
    new_product = add_product(
        name="Mouse",
        price=50,
        category="Electronics",
        in_stock=True
    )
    
    assert new_product["id"] == 2
    assert new_product["name"] == "Mouse"
    assert new_product["price"] == 50
    
    # Verify it was saved
    products = list_products()
    assert len(products) == 2


def test_get_statistics(temp_products_file):
    """Test getting product statistics"""
    stats = get_statistics()
    
    assert stats["total_count"] == 1
    assert stats["average_price"] == 1000
    assert "Electronics" in stats["categories"]
    assert stats["in_stock_count"] == 1


def test_get_statistics_empty():
    """Test statistics with no products"""
    # Mock empty products list
    import mcp_server.server as server
    original_load = server.load_products
    server.load_products = lambda: []
    
    stats = get_statistics()
    
    assert stats["total_count"] == 0
    assert stats["average_price"] == 0
    assert stats["categories"] == []
    
    # Restore
    server.load_products = original_load


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
