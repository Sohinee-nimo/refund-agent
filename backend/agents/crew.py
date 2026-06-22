"""
crew.py — CrewAI Crew Definition
Wires together the three agents and tasks into a
sequential pipeline with real-time log callbacks.
"""

import asyncio
from typing import Callable, Optional
from crewai import Crew, Process
from backend.agents.tasks import (
    get_crm_lookup_task,
    get_policy_check_task,
    get_decision_task,
)


def build_crew(
    customer_message: str,
    log_callback: Optional[Callable[[dict], None]] = None,
) -> Crew:
    """
    Build and return the refund processing crew.

    Args:
        customer_message: the customer's refund request text
        log_callback: optional function to receive real-time log events
                      for streaming to the admin dashboard via WebSocket

    Returns:
        Configured CrewAI Crew ready to kick off
    """

    # Build tasks with customer message context
    task1 = get_crm_lookup_task(customer_message)
    task2 = get_policy_check_task()
    task3 = get_decision_task(customer_message)

    crew = Crew(
        agents=[
            task1.agent,
            task2.agent,
            task3.agent,
        ],
        tasks=[task1, task2, task3],
        process=Process.sequential,   # Agents run one after another
        verbose=True,                 # Full terminal logging
        memory=False,                 # Stateless per request
    )

    return crew


def run_refund_crew(
    customer_message: str,
    log_callback: Optional[Callable[[dict], None]] = None,
) -> dict:
    """
    Run the full refund processing crew synchronously.
    Returns the final result plus structured logs for the admin dashboard.

    Args:
        customer_message: the customer's refund request text
        log_callback: optional callback for real-time log streaming

    Returns:
        dict with keys: response, logs, decision, success
    """
    logs = []

    def _log(event: dict):
        """Internal log collector + optional external callback."""
        logs.append(event)
        if log_callback:
            log_callback(event)

    try:
        _log({
            "type": "crew_start",
            "message": "🚀 Refund processing crew started",
            "data": {"customer_message": customer_message},
        })

        crew = build_crew(customer_message, log_callback=_log)

        _log({
            "type": "agent_start",
            "agent": "CRM Specialist",
            "message": "🕵️ CRM Agent: Looking up customer profile...",
        })

        # Run the crew
        result = crew.kickoff()

        # Extract final response text
        if hasattr(result, "raw"):
            final_response = result.raw
        elif hasattr(result, "output"):
            final_response = result.output
        else:
            final_response = str(result)

        # Determine decision from response text
        decision = "UNKNOWN"
        response_upper = final_response.upper()
        if "APPROVED" in response_upper or "✅" in final_response:
            decision = "APPROVED"
        elif "DENIED" in response_upper or "❌" in final_response:
            decision = "DENIED"
        elif "ESCALATED" in response_upper or "⚠️" in final_response:
            decision = "ESCALATED"
        elif "PARTIAL" in response_upper:
            decision = "PARTIAL"

        _log({
            "type": "crew_complete",
            "message": f"✅ Crew completed — Decision: {decision}",
            "data": {"decision": decision},
        })

        return {
            "success": True,
            "response": final_response,
            "decision": decision,
            "logs": logs,
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
    
    # Handle rate limit gracefully
        if "rate_limit" in str(e).lower() or "429" in str(e):
            return {
                "success": False,
                "response": "I'm processing a lot of requests right now. Please wait 30 seconds and try again.",
                "decision": "RATE_LIMITED",
                "logs": logs,
                "error": str(e),
            }
    
    return {
        "success": False,
        "response": "I encountered an issue. Please try again or contact support.",
        "decision": "ERROR",
        "logs": logs,
        "error": str(e),
    }


async def run_refund_crew_async(
    customer_message: str,
    log_callback=None,
) -> dict:
    """
    Async wrapper for run_refund_crew.
    Uses a fresh event loop in a thread pool to avoid conflict.
    """
    import concurrent.futures
    loop = asyncio.get_event_loop()

    with concurrent.futures.ThreadPoolExecutor() as pool:
        result = await loop.run_in_executor(
            pool,
            lambda: run_refund_crew(customer_message, log_callback)
        )
    return result