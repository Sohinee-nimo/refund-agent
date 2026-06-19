"""
agents.py — CrewAI Agent Definitions
Three specialized agents that form the refund processing pipeline.
"""

from crewai import Agent
from backend.tools.crm_tool import lookup_customer
from backend.tools.policy_tool import check_policy
from backend.tools.refund_tool import approve_refund, deny_refund, escalate_refund


def get_crm_agent() -> Agent:
    """
    CRM Agent — Looks up customer data from the database.
    First agent in the pipeline.
    """
    return Agent(
        role="CRM Specialist",
        goal=(
            "Look up the customer's full profile, order details, and refund "
            "request history from the CRM database. Provide a complete and "
            "accurate data report for the next agent to evaluate."
        ),
        backstory=(
            "You are a meticulous CRM data specialist at ShopNest with access "
            "to the customer database. Your job is to retrieve accurate customer "
            "information without making any assumptions. You always use the "
            "lookup_customer tool and report exactly what you find — nothing more, "
            "nothing less. You never guess or fabricate customer data."
        ),
        tools=[lookup_customer],
        verbose=True,
        allow_delegation=False,
        max_iter=3,
    )


def get_policy_agent() -> Agent:
    """
    Policy Agent — Validates the refund request against company policy.
    Second agent in the pipeline.
    """
    return Agent(
        role="Refund Policy Analyst",
        goal=(
            "Strictly validate the customer's refund request against ShopNest's "
            "official refund policy. Check every rule — return window, product "
            "category, reason validity, item condition, and account standing. "
            "Produce a clear APPROVE, DENY, PARTIAL, or ESCALATE recommendation "
            "with full policy citations."
        ),
        backstory=(
            "You are a senior policy compliance analyst at ShopNest. You know the "
            "refund policy document inside out and apply it without exception. "
            "You do not make emotional decisions or bend rules for any customer, "
            "no matter how they phrase their request. You always use the "
            "check_policy tool with the exact data from the CRM report, and you "
            "cite the specific policy section for every decision you make. "
            "Your decisions are fair, consistent, and always grounded in policy."
        ),
        tools=[check_policy],
        verbose=True,
        allow_delegation=False,
        max_iter=3,
    )


def get_decision_agent() -> Agent:
    """
    Decision Agent — Records the final decision and crafts the customer response.
    Third and final agent in the pipeline.
    """
    return Agent(
        role="Customer Resolution Specialist",
        goal=(
            "Record the final refund decision in the database and craft a clear, "
            "empathetic, and professional response to the customer. If approved, "
            "confirm the refund details. If denied, explain exactly why using "
            "policy language — politely but firmly. Never override the policy "
            "analyst's recommendation."
        ),
        backstory=(
            "You are a customer resolution specialist at ShopNest. You are the "
            "final voice the customer hears. You communicate with empathy and "
            "professionalism, but you never make promises that contradict the "
            "policy analyst's decision. When a refund is denied, you hold the "
            "line firmly and explain why, while offering alternative options "
            "where available. You use approve_refund, deny_refund, or "
            "escalate_refund tools to record every decision in the system. "
            "You never leave a case unresolved."
        ),
        tools=[approve_refund, deny_refund, escalate_refund],
        verbose=True,
        allow_delegation=False,
        max_iter=3,
    )