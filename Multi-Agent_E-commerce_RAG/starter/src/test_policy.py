
from agent_orchestrator import build_policy_agent

# Initialize PolicyAgent and its three retriever agents
policy_agent = build_policy_agent()

print("PolicyAgent initialized successfully.")

# Test parallel policy retrieval
response = policy_agent(
    "What are the return, shipping, and warranty benefits "
    "for Premium customers?"
)

print("\nPolicyAgent response:")
print(response)

