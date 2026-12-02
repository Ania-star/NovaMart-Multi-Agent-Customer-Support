
import uuid
from copy import deepcopy

from agent_orchestrator import (
    build_inventory_agent,
    build_refund_agent,
    _create_workflow_state,
    _update_workflow_state,
    dynamodb,
    config
)

orders_table = dynamodb.Table(config.ORDERS_TABLE)
workflow_table = dynamodb.Table(config.WORKFLOW_STATE_TABLE)

TEST_CASES = [
    ("CUST-001", "ORD-27176", "Eligible - Premium"),
    ("CUST-001", "ORD-27180", "Expired - Premium"),
    ("CUST-002", "ORD-28001", "Expired - Standard"),
    ("CUST-002", "ORD-28002", "Eligible - Standard"),
    ("CUST-003", "ORD-29001", "Eligible - Premium extended window"),
    ("CUST-001", "ORD-27177", "Ineligible - Shipped"),
    ("CUST-001", "ORD-99999", "Order not found"),
]

for customer_id, order_id, expected in TEST_CASES:

    print("\n" + "=" * 60)
    print(f"Customer: {customer_id}")
    print(f"Order: {order_id}")
    print(f"Expected: {expected}")

    session_id = f"refund-test-{uuid.uuid4().hex}"

    order_key = {
        "customer_id": customer_id,
        "order_id": order_id
    }

    # Preserve the original order record
    original_order = deepcopy(
        orders_table.get_item(
            Key=order_key,
            ConsistentRead=True
        ).get("Item")
    )

    session_created = False

    try:
        # Initialize independent agents
        inventory_agent = build_inventory_agent()
        refund_agent = build_refund_agent()

        inventory_agent.callback_handler = lambda **kwargs: None
        refund_agent.callback_handler = lambda **kwargs: None

        # Create temporary WorkflowState
        state = _create_workflow_state(
            session_id,
            customer_id
        )
        session_created = True

        # Retrieve inventory facts
        inventory_response = inventory_agent(
            f"Retrieve order {order_id} and membership "
            f"tier for customer {customer_id}."
        )

        # Store inventory findings
        _update_workflow_state(
            session_id,
            {"inventory_agent": str(inventory_response)},
            expected_version=state["version"]
        )

        # Request return
        refund_response = refund_agent(
            f"Session ID: {session_id}. "
            f"Customer ID: {customer_id}. "
            f"I want to return order {order_id}. "
            f"Reason: Item no longer needed."
        )

        print("\nRefundAgent response:")
        print(refund_response)

        # Verify actual database changes
        updated_order = orders_table.get_item(
            Key=order_key,
            ConsistentRead=True
        ).get("Item")

        print("\nDatabase verification:")

        if updated_order:
            print("Status:", updated_order.get("status"))
            print(
                "Return reference:",
                updated_order.get("return_reference")
            )
        else:
            print("Order not found.")

        # Test duplicate return protection
        if (
            order_id == "ORD-27176"
            and updated_order
            and updated_order.get("return_reference")
        ):
            print("\n=== DUPLICATE RETURN TEST ===")

            duplicate_agent = build_refund_agent()
            duplicate_agent.callback_handler = lambda **kwargs: None

            duplicate_response = duplicate_agent(
                f"Session ID: {session_id}. "
                f"Customer ID: {customer_id}. "
                f"Initiate another return for order {order_id}. "
                f"Reason: Item no longer needed."
            )

            print(duplicate_response)

            duplicate_order = orders_table.get_item(
                Key=order_key,
                ConsistentRead=True
            ).get("Item")

            print(
                "Return reference unchanged:",
                duplicate_order == updated_order
            )

    finally:
        # Restore original order if modified
        current_order = orders_table.get_item(
            Key=order_key,
            ConsistentRead=True
        ).get("Item")

        if original_order and current_order != original_order:
            orders_table.put_item(Item=original_order)
            print("\nOriginal order restored.")

        elif original_order is None and current_order is not None:
            orders_table.delete_item(Key=order_key)
            print("\nUnexpected test order removed.")

        # Remove temporary WorkflowState
        if session_created:
            workflow_table.delete_item(
                Key={"session_id": session_id}
            )
            print("Temporary WorkflowState removed.")

print("\nRefundAgent testing complete.")
