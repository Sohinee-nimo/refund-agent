"""
crm_tool.py — CRM Lookup Tool
Used by the CRM Agent to fetch customer and order details from SQLite.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))

from crewai.tools import tool
from sqlalchemy.orm import Session
from backend.data.models import SessionLocal, Customer, Order, RefundRequest


def _get_customer_data(db: Session, search_term: str) -> dict:
    """Search customer by name, email, or order number."""

    customer = db.query(Customer).filter(
        Customer.email.ilike(f"%{search_term}%")
    ).first()

    if not customer:
        customer = db.query(Customer).filter(
            Customer.name.ilike(f"%{search_term}%")
        ).first()

    if not customer:
        order = db.query(Order).filter(
            Order.order_number.ilike(f"%{search_term}%")
        ).first()
        if order:
            customer = db.query(Customer).filter(
                Customer.id == order.customer_id
            ).first()

    if not customer:
        return {"error": f"No customer found for: '{search_term}'"}

    order = db.query(Order).filter(
        Order.customer_id == customer.id
    ).order_by(Order.id.desc()).first()

    refund = None
    if order:
        refund = db.query(RefundRequest).filter(
            RefundRequest.order_id == order.id
        ).order_by(RefundRequest.id.desc()).first()

    days_since_delivery = None
    if order and order.delivery_date:
        from datetime import datetime
        try:
            delivery = datetime.strptime(order.delivery_date, "%Y-%m-%d")
            days_since_delivery = (datetime.now() - delivery).days
        except Exception:
            days_since_delivery = None

    return {
        "customer": {
            "name": customer.name,
            "email": customer.email,
            "membership_tier": customer.membership_tier,
            "refund_count_last_12_months": customer.refund_count_last_12_months,
            "is_flagged": customer.is_flagged,
        },
        "order": {
            "order_number": order.order_number if order else None,
            "product_name": order.product_name if order else None,
            "product_category": order.product_category if order else None,
            "amount": order.amount if order else None,
            "delivery_date": order.delivery_date if order else None,
            "status": order.status if order else None,
            "is_delivered": order.is_delivered if order else None,
            "days_since_delivery": days_since_delivery,
        },
        "refund_request": {
            "reason": refund.reason if refund else None,
            "reason_category": refund.reason_category if refund else None,
            "item_condition": refund.item_condition if refund else None,
            "has_proof": refund.has_proof if refund else None,
        } if refund else None,
    }


@tool("lookup_customer")
def lookup_customer(search_term: str) -> str:
    """
    Look up a customer profile from the CRM database.
    Input: customer name, email, or order number.
    Returns customer profile, order details, and refund request data.
    """
    db = SessionLocal()
    try:
        result = _get_customer_data(db, search_term)

        if "error" in result:
            return f"NOT_FOUND: '{search_term}' is not registered in our system."

        c = result["customer"]
        o = result["order"]
        r = result["refund_request"]

        return f"""
CUSTOMER: {c['name']} | {c['membership_tier'].upper()} | FLAGGED:{c['is_flagged']} | REFUNDS:{c['refund_count_last_12_months']}
ORDER: {o['order_number']} | {o['product_name']} | {o['product_category']} | ₹{o['amount']}
DELIVERY: {o['delivery_date']} | {o['days_since_delivery']}days ago | DELIVERED:{o['is_delivered']}
REFUND_REASON: {r['reason'] if r else 'None'}
REASON_CATEGORY: {r['reason_category'] if r else 'N/A'}
CONDITION: {r['item_condition'] if r else 'N/A'} | HAS_PROOF:{r['has_proof'] if r else 'N/A'}
""".strip()

    except Exception as e:
        return f"CRM ERROR: {str(e)}"
    finally:
        db.close()