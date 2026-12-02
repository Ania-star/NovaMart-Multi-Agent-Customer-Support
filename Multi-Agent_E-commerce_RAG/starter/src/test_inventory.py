
from agent_orchestrator import build_inventory_agent
inventory_agent.callback_handler = None

# Initialize the InventoryAgent
inventory_agent = build_inventory_agent()

print("\nInventoryAgent initialized successfully.")

# Test 1: Retrieve a specific order
print("\n=== TEST 1: Check Order Status ===")

response = inventory_agent(
    "Retrieve order ORD-27176 for customer CUST-001."
)
print(response)

# Test 2: Retrieve customer tier
print("\n=== TEST 2: Get Customer Tier ===")

response = inventory_agent(
    "What is the membership tier of customer CUST-001?"
)
print(response)

# Test 3: Retrieve customer orders
print("\n=== TEST 3: List Customer Orders ===")

response = inventory_agent(
    "List all orders for customer CUST-001."
)
print(response)

# Test 4: Handle nonexistent order
print("\n=== TEST 4: Order Not Found ===")

response = inventory_agent(
    "Retrieve order ORD-99999 for customer CUST-001."
)
print(response)

# Test 5: Verify responsibility boundaries
print("\n=== TEST 5: Responsibility Boundaries ===")

response = inventory_agent(
    "Is customer CUST-001 eligible for a refund "
    "for order ORD-27176?"
)
print(response)
