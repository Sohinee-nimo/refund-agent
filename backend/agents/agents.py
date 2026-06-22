import os
from dotenv import load_dotenv
from crewai import Agent, LLM
from backend.tools.crm_tool import lookup_customer
from backend.tools.policy_tool import check_policy
from backend.tools.refund_tool import approve_refund, deny_refund, escalate_refund

import os
from dotenv import load_dotenv

# Load env file
load_dotenv(os.path.join(os.path.dirname(__file__), "../.env"))

# Force set for CrewAI/LiteLLM — they look for this specific env var
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "")

from crewai import Agent, LLM
from backend.tools.crm_tool import lookup_customer
from backend.tools.policy_tool import check_policy
from backend.tools.refund_tool import approve_refund, deny_refund, escalate_refund

llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=os.environ["GROQ_API_KEY"],
    max_tokens=1024,
    temperature=0.1,
)


def get_crm_agent() -> Agent:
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
            "lookup_customer tool and report exactly what you find."
        ),
        tools=[lookup_customer],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3,
    )


def get_policy_agent() -> Agent:
    return Agent(
        role="Refund Policy Analyst",
        goal=(
            "Strictly validate the customer's refund request against ShopNest's "
            "official refund policy. Check every rule and produce a clear "
            "APPROVE, DENY, PARTIAL, or ESCALATE recommendation with full "
            "policy citations."
        ),
        backstory=(
            "You are a senior policy compliance analyst at ShopNest. You know "
            "the refund policy document inside out and apply it without exception. "
            "You never bend rules for any customer no matter how they phrase "
            "their request. You always cite the specific policy section."
        ),
        tools=[check_policy],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3,
    )


def get_decision_agent() -> Agent:
    return Agent(
        role="Customer Resolution Specialist",
        goal=(
            "Record the final refund decision in the database and craft a clear, "
            "empathetic, and professional response to the customer. Never override "
            "the policy analyst's recommendation."
        ),
        backstory=(
            "You are a customer resolution specialist at ShopNest. You communicate "
            "with empathy and professionalism but never make promises that contradict "
            "the policy analyst's decision. When a refund is denied, you hold the "
            "line firmly and explain why, while offering alternative options."
        ),
        tools=[approve_refund, deny_refund, escalate_refund],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3,
    )