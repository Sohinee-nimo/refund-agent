"""
tasks.py — CrewAI Task Definitions
One task per agent, chained sequentially.
Each task receives the output of the previous task as context.
"""

from crewai import Task
from backend.agents.agents import get_crm_agent, get_policy_agent, get_decision_agent


def get_crm_lookup_task(customer_message: str) -> Task:
    """
    Task 1 — CRM Lookup
    Extract customer identifier from message and fetch their full profile.
    """
    return Task(
        description=f"""
A customer has submitted the following refund request:

"{customer_message}"

Your job:
1. Extract the customer's name, email, or order number from their message.
2. Use the lookup_customer tool to fetch their full profile from the CRM.
3. Report ALL fields returned — do not omit any data.
4. If no customer is found, report that clearly.

Be thorough. The next agent depends entirely on your data.
""",
        expected_output="""
A complete CRM report containing:
- Full customer profile (name, email, membership tier, refund history, flagged status)
- Full order details (order number, product, category, amount, delivery date, days since delivery)
- Refund request details (reason, reason category, item condition, proof status)
""",
        agent=get_crm_agent(),
    )


def get_policy_check_task() -> Task:
    """
    Task 2 — Policy Validation
    Use the CRM data to run a full policy check.
    """
    return Task(
        description="""
Using the CRM data from the previous task, validate the refund request
against ShopNest's official refund policy.

Your job:
1. Extract all required fields from the CRM report:
   - days_since_delivery
   - membership_tier
   - product_category
   - reason_category
   - item_condition
   - has_proof
   - refund_count_last_12_months
   - is_flagged
   - order amount

2. Call the check_policy tool with these exact values.
3. Report the full policy decision with all rule checks.
4. Never skip a rule. Never assume a field — use only what CRM provided.

Important: If the customer account is flagged or has more than 3 refunds,
the policy tool will recommend escalation — report that faithfully.
""",
        expected_output="""
A complete policy validation report containing:
- Final decision: APPROVE / DENY / PARTIAL APPROVE / ESCALATE
- Every policy rule checked with pass/fail status
- The specific violation(s) if denied
- The recommended refund amount
- Policy section citations for the decision
""",
        agent=get_policy_agent(),
    )


def get_decision_task(customer_message: str) -> Task:
    """
    Task 3 — Final Decision + Customer Response
    Record the decision in the database and respond to the customer.
    """
    return Task(
        description=f"""
Based on the CRM data and policy check from previous tasks, record
the final decision and craft a professional customer response.

Original customer message: "{customer_message}"

Your job:
1. Read the policy decision (APPROVE / DENY / PARTIAL / ESCALATE).
2. Call the appropriate tool:
   - approve_refund → if APPROVE or PARTIAL APPROVE
   - deny_refund → if DENY
   - escalate_refund → if ESCALATE
3. Use the order_number from the CRM report.
4. Write clear agent_notes explaining the decision.
5. Craft a warm, professional response to the customer that:
   - Addresses them by name
   - States the decision clearly
   - Explains WHY using plain language (not policy jargon)
   - If approved: gives refund amount and timeline
   - If denied: holds the line firmly but kindly, offers alternatives
   - If escalated: reassures them a human will follow up within 24 hours

Never reverse or soften the policy analyst's decision.
Never promise something the policy doesn't allow.
""",
        expected_output="""
1. Confirmation that the database was updated with the decision.
2. A complete, professional customer-facing response message that:
   - Greets customer by name
   - States the final decision clearly (approved/denied/escalated)
   - Explains the reason in plain, empathetic language
   - Includes refund amount and timeline if approved
   - Offers alternatives if denied
   - Is ready to be sent to the customer as-is
""",
        agent=get_decision_agent(),
    )