"""
tasks.py — CrewAI Task Definitions
One task per agent, chained sequentially.
Each task receives the output of the previous task as context.
"""

from crewai import Task
from backend.agents.agents import get_crm_agent, get_policy_agent, get_decision_agent


def get_crm_lookup_task(customer_message: str) -> Task:
    return Task(
        description=f"""
Customer message: "{customer_message}"
Use lookup_customer tool to find the customer by name, email, or order number.
Report all fields returned exactly as found.
If not found, report: "Customer not registered in system."
""",
        expected_output="Complete CRM report with customer, order, and refund request details.",
        agent=get_crm_agent(),
    )


def get_policy_check_task() -> Task:
    return Task(
        description="""
Using CRM data from previous task, call check_policy tool with exact values:
- days_since_delivery, membership_tier, product_category
- reason_category, item_condition, has_proof
- refund_count_last_12_months, is_flagged, order_amount
Report the full policy decision returned by the tool.
""",
        expected_output="Policy decision: APPROVE, DENY, PARTIAL, or ESCALATE with reasons.",
        agent=get_policy_agent(),
    )


def get_decision_task(customer_message: str) -> Task:
    return Task(
        description=f"""
Original message: "{customer_message}"

If customer not found: respond warmly asking for correct details. Skip tools.

If customer found:
1. Call approve_refund, deny_refund, or escalate_refund with order_number
2. Write a warm 2-3 sentence response using customer's first name
3. Never show internal codes or raw policy text
4. Be empathetic but firm if denying
""",
        expected_output="Database updated and warm conversational response to customer.",
        agent=get_decision_agent(),
    )