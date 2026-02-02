"""
MCP Server for Product Management
Provides tools for listing, searching, adding products and getting statistics
"""
import json
import os
from typing import List, Dict, Any, Optional
from pathlib import Path
from fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("product-manager")

# Path to products data file
DATA_FILE = Path(__file__).parent / "products.json"


def load_products() -> List[Dict[str, Any]]:
    """Load products from JSON file"""
    if not DATA_FILE.exists():
        return []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading products: {e}")
        return []


def save_products(products: List[Dict[str, Any]]) -> None:
    """Save products to JSON file"""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(products, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error saving products: {e}")
        raise


@mcp.tool()
def list_products(category: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get list of all products or filter by category
    
    Args:
        category: Optional category name to filter products
        
    Returns:
        List of product dictionaries
    """
    products = load_products()
    
    if category:
        products = [p for p in products if p.get('category', '').lower() == category.lower()]
    
    return products


@mcp.tool()
def get_product(product_id: int) -> Dict[str, Any]:
    """
    Get product by ID
    
    Args:
        product_id: Product ID to search for
        
    Returns:
        Product dictionary
        
    Raises:
        ValueError: If product not found
    """
    products = load_products()
    
    for product in products:
        if product.get('id') == product_id:
            return product
    
    raise ValueError(f"Product with ID {product_id} not found")


@mcp.tool()
def add_product(
    name: str,
    price: float,
    category: str,
    in_stock: bool = True
) -> Dict[str, Any]:
    """
    Add a new product
    
    Args:
        name: Product name
        price: Product price
        category: Product category
        in_stock: Product availability status
        
    Returns:
        Created product dictionary
    """
    products = load_products()
    
    # Generate new ID
    new_id = max([p.get('id', 0) for p in products], default=0) + 1
    
    new_product = {
        "id": new_id,
        "name": name,
        "price": price,
        "category": category,
        "in_stock": in_stock
    }
    
    products.append(new_product)
    save_products(products)
    
    return new_product


@mcp.tool()
def get_statistics() -> Dict[str, Any]:
    """
    Get statistics about products
    
    Returns:
        Dictionary with count, average price, categories
    """
    products = load_products()
    
    if not products:
        return {
            "total_count": 0,
            "average_price": 0,
            "categories": [],
            "in_stock_count": 0
        }
    
    total_count = len(products)
    average_price = sum(p.get('price', 0) for p in products) / total_count
    categories = list(set(p.get('category', '') for p in products))
    in_stock_count = sum(1 for p in products if p.get('in_stock', False))
    
    return {
        "total_count": total_count,
        "average_price": round(average_price, 2),
        "categories": categories,
        "in_stock_count": in_stock_count
    }


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
