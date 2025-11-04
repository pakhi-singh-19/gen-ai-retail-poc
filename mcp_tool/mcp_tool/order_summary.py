from mcp.server.fastmcp import FastMCP
import json
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

mcp = FastMCP("Order_Summary")

def load_orders():
    """Load mock orders from JSON file."""
    file_path = os.path.join(os.path.dirname(__file__), "data", "orders.json")
    with open(file_path, "r", encoding="utf-8") as f:
        orders = json.load(f)
    logging.info("Orders loaded successfully.")
    return orders

# Load mock orders at startup
mock_orders = load_orders()

@mcp.tool()
def get_order_summary(order_id: str):
    """
    Get the summary of an order by order_id.
    Args: Customer's order_id
    """
    logging.info(f"Received request for order ID: {order_id}")
    order = mock_orders.get(order_id)
    if not order:
        # return json.dumps({
        return {
            "status_code": 404,
            "message": f"No order found with ID {order_id}",
            "data": None
        }
    logging.info(f"Order found: {order_id}")
    # return json.dumps({
    return {
        "status_code": 200,
        "message": "Order found",
        "data": {
            "order_id": order["order_id"],
            "status": order["order_status"],
            "expected_delivery": order.get("delivery_date", "Not available"),
            "order_amount": order["order_amount"],
            "product_id": order["product_id"],
            "product_short_description": order["product_short_description"]
        }
    }

# The transport="stdio" tells the server to use standard input-output (stdin and stdout) to receive and respond to tool function calls.

if __name__ == "__main__":
    logging.info("Starting MCP server...")
    mcp.run(transport="stdio")


# The transport="streamable-http" tells the server to run as an API to receive and respond to tool function calls.
# we can give the host and port for this MCP Server

# if __name__ == "__main__":
#     mcp.run(transport="streamable-http")