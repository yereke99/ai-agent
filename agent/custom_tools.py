"""
Custom tools for the LangGraph agent
Includes calculator and formatter tools
"""
from typing import Dict, Any
from langchain_core.tools import tool


@tool
def calculator(expression: str) -> str:
    """
    Calculate mathematical expressions
    
    Args:
        expression: Mathematical expression to evaluate (e.g., "2 + 2", "10 * 0.15")
        
    Returns:
        Result of the calculation as string
    """
    try:
        # Safe evaluation of mathematical expressions
        allowed_names = {
            'abs': abs, 'round': round, 'min': min, 'max': max,
            'sum': sum, 'pow': pow
        }
        result = eval(expression, {"__builtins__": {}}, allowed_names)
        return str(result)
    except Exception as e:
        return f"Error calculating: {str(e)}"


@tool
def format_price(price: float, discount_percent: float = 0) -> Dict[str, Any]:
    """
    Format price with optional discount calculation
    
    Args:
        price: Original price
        discount_percent: Discount percentage (0-100)
        
    Returns:
        Dictionary with original price, discount, and final price
    """
    try:
        discount_amount = price * (discount_percent / 100)
        final_price = price - discount_amount
        
        return {
            "original_price": round(price, 2),
            "discount_percent": discount_percent,
            "discount_amount": round(discount_amount, 2),
            "final_price": round(final_price, 2),
            "formatted": f"{round(final_price, 2)} руб. (скидка {discount_percent}%)"
        }
    except Exception as e:
        return {"error": str(e)}


@tool
def format_product_list(products: list) -> str:
    """
    Format list of products into readable text
    
    Args:
        products: List of product dictionaries
        
    Returns:
        Formatted string with product information
    """
    if not products:
        return "Продукты не найдены"
    
    result = []
    for i, product in enumerate(products, 1):
        status = "✓ В наличии" if product.get('in_stock') else "✗ Нет в наличии"
        result.append(
            f"{i}. {product.get('name')} - {product.get('price')} руб. "
            f"({product.get('category')}) [{status}]"
        )
    
    return "\n".join(result)


def get_custom_tools():
    """Return list of all custom tools"""
    return [calculator, format_price, format_product_list]
