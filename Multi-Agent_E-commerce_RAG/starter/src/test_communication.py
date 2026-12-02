
import uuid

from agent_orchestrator import (
    build_communication_agent,
    _create_workflow_state,
    _update_workflow_state,
    dynamodb,
    config
)

session_id = f"communication-test-{uuid.uuid4().hex}"
customer_id = "CUST-001"

# Create CommunicationAgent
communication_agent = build_communication_agent()
communication_agent.callback_handler = lambda **kwargs: None

# Create temporary WorkflowState
state = _create_workflow_state(session_id, customer_id)

try:
    # Store sample findings from previous agents
    _update_workflow_state(
        session_id,
        {
            "inventory_agent": (
                "Customer CUST-001 is a Premium member. "
                "Order ORD-27176 contains Wireless Headphones Pro. "
                "Order status: delivered."
            ),
            "policy_agent": (
                "Premium customers have a 60-day return window."
            ),
            "refund_agent": (
                "Order ORD-27176 is eligible for return. "
                "No return has been initiated."
            )
        },
        expected_version=state["version"]
    )

    # Invoke CommunicationAgent
    response = communication_agent(
        f"Session ID: {session_id}. "
        f"Customer ID: {customer_id}. "
        "Original request: Can I return my wireless headphones?"
    )

    print("\nCommunicationAgent response:")
    print(response)

finally:
    # Remove temporary WorkflowState
    dynamodb.Table(config.WORKFLOW_STATE_TABLE).delete_item(
        Key={"session_id": session_id}
    )

    print("\nTemporary WorkflowState removed.")
