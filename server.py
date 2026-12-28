"""MCP server exposing exactly four core Kirana assistant tools."""

from mcp.server.fastmcp import FastMCP

from core.inventory import check_stock as check_stock_service, low_stock as low_stock_service
from core.billing import create_bill as create_bill_service
from core.sales import sales_summary as sales_summary_service

mcp = FastMCP("Mana Kirana AI")

@mcp.tool()
def check_stock(item: str) -> dict:
    """Search a product by name or alias and return quantity, unit, selling price, and reorder level."""
    return check_stock_service(item)

@mcp.tool()
def create_bill(items: list[dict]) -> dict:
    """Validate items and backend prices, create a pending bill, and require explicit owner approval before stock changes."""
    return create_bill_service(items)

@mcp.tool()
def low_stock(limit: int | None = None) -> dict:
    """Return products below their reorder level with names, quantities, units, prices, and restock suggestions."""
    if limit is not None and (limit < 1 or limit > 100):
        return {"ok": False, "error": "invalid_limit", "message": "Limit must be from 1 to 100."}
    return low_stock_service(limit)

@mcp.tool()
def sales_summary(date: str | None = None) -> dict:
    """Summarize sales for a date, including revenue, bills, cost, profit, and top-selling products."""
    return sales_summary_service(date)

if __name__ == "__main__":
    mcp.run()
