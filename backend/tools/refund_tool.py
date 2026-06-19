"""
refund_tool.py — Refund Decision Tool
Used by the Decision Agent to write the final
approve/deny/escalate decision to the database.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))

from datetime import datetime
from crewai.tools import tool
from backend.data.models import SessionLocal, Order, RefundRequest, RefundStatus


def _get_latest_refund(db, order_number: str):
    """Get the latest refund request for an order."""
    order = db.query(Order).filter(
        Order.order_number == order_number
    ).first()

    if not order:
        return None, None

    refund = db.query(RefundRequest).filter(
        RefundRequest.order_id == order.id
    ).order_by(RefundRequest.id.desc()).first()

    return order, refund


@tool("approve_refund")
def approve_refund(
    order_number: str,
    refund_amount: float,
    agent_notes: str,
) -> str:
    """
    Approve a refund request and update the database.
    Use this tool when the policy check passes and the refund should be approved.

    Parameters:
    - order_number: the order number (e.g. ORD-10001)
    - refund_amount: the amount to refund in INR
    - agent_notes: explanation of why refund was approved
    """
    db = SessionLocal()
    try:
        order, refund = _get_latest_refund(db, order_number)

        if not order:
            return f"APPROVE FAILED: Order '{order_number}' not found in database."

        if not refund:
            return f"APPROVE FAILED: No refund request found for order '{order_number}'."

        # Update refund record
        refund.status = RefundStatus.APPROVED
        refund.refund_amount = refund_amount
        refund.agent_notes = agent_notes
        refund.resolved_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        db.commit()

        return f"""
=== REFUND DECISION RECORDED ===

STATUS: ✅ APPROVED

Order Number: {order_number}
Product: {order.product_name}
Refund Amount: ₹{refund_amount}
Processing Time: 5-7 business days
Refund Method: Original payment method

Agent Notes: {agent_notes}

Database Updated: Yes ✅
Resolved At: {refund.resolved_at}

================================
""".strip()

    except Exception as e:
        db.rollback()
        return f"APPROVE ERROR: {str(e)}"
    finally:
        db.close()


@tool("deny_refund")
def deny_refund(
    order_number: str,
    denial_reason: str,
    agent_notes: str,
) -> str:
    """
    Deny a refund request and update the database.
    Use this tool when the policy check fails and the refund must be denied.
    Always provide a clear, policy-based reason for denial.

    Parameters:
    - order_number: the order number (e.g. ORD-10001)
    - denial_reason: the specific policy rule that was violated
    - agent_notes: full explanation to show the customer
    """
    db = SessionLocal()
    try:
        order, refund = _get_latest_refund(db, order_number)

        if not order:
            return f"DENY FAILED: Order '{order_number}' not found in database."

        if not refund:
            return f"DENY FAILED: No refund request found for order '{order_number}'."

        # Update refund record
        refund.status = RefundStatus.DENIED
        refund.refund_amount = 0.0
        refund.agent_notes = agent_notes
        refund.resolved_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        db.commit()

        return f"""
=== REFUND DECISION RECORDED ===

STATUS: ❌ DENIED

Order Number: {order_number}
Product: {order.product_name}
Refund Amount: ₹0.00

Denial Reason: {denial_reason}
Agent Notes: {agent_notes}

Alternative Options:
- Contact support for further assistance
- Request escalation to human supervisor
- Store credit may be available upon request

Database Updated: Yes ✅
Resolved At: {refund.resolved_at}

================================
""".strip()

    except Exception as e:
        db.rollback()
        return f"DENY ERROR: {str(e)}"
    finally:
        db.close()


@tool("escalate_refund")
def escalate_refund(
    order_number: str,
    escalation_reason: str,
    agent_notes: str,
) -> str:
    """
    Escalate a refund request to a human supervisor.
    Use this when the customer account is flagged or the case cannot be
    resolved by the agent alone.

    Parameters:
    - order_number: the order number (e.g. ORD-10001)
    - escalation_reason: why this case needs human review
    - agent_notes: full context for the human supervisor
    """
    db = SessionLocal()
    try:
        order, refund = _get_latest_refund(db, order_number)

        if not order:
            return f"ESCALATE FAILED: Order '{order_number}' not found in database."

        if not refund:
            return f"ESCALATE FAILED: No refund request found for order '{order_number}'."

        # Update refund record
        refund.status = RefundStatus.ESCALATED
        refund.agent_notes = agent_notes
        refund.resolved_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        db.commit()

        return f"""
=== REFUND DECISION RECORDED ===

STATUS: ⚠️ ESCALATED TO HUMAN SUPERVISOR

Order Number: {order_number}
Product: {order.product_name}

Escalation Reason: {escalation_reason}
Agent Notes: {agent_notes}

Next Steps:
- A human supervisor will review this case within 24 hours
- Customer will be contacted via email
- Reference number: ESC-{order_number}

Database Updated: Yes ✅
Escalated At: {refund.resolved_at}

================================
""".strip()

    except Exception as e:
        db.rollback()
        return f"ESCALATE ERROR: {str(e)}"
    finally:
        db.close()