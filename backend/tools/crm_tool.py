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

    # Try by email
    customer = db.query(Customer).filter(
        Customer.email.ilike(f"%{search_term}%")
    ).first()

    # Try by name
    if not customer:
        customer = db.query(Customer).filter(
            Customer.name.ilike(f"%{search_term}%")
        ).first()

    # Try by order number
    if not customer:
        order = db.query(Order).filter(
            Order.order_number.ilike(f"%{search_term}%")
        ).first()
        if order:
            customer = db.query(Customer).filter(
                Customer.id == order.customer_id
            ).first()

    if not customer:
        return {"error": f"No customer found for search term: '{search_term}'"}

    # Get latest order
    order = db.query(Order).filter(
        Order.customer_id == customer.id
    ).order_by(Order.id.desc()).first()

    # Get latest refund request
    refund = None
    if order:
        refund = db.query(RefundRequest).filter(
            RefundRequest.order_id == order.id
        ).order_by(RefundRequest.id.desc()).first()

    # Calculate days since delivery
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
            "id": customer.id,
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone,
            "membership_tier": customer.membership_tier,
            "account_created": customer.account_created,
            "refund_count_last_12_months": customer.refund_count_last_12_months,
            "is_flagged": customer.is_flagged,
        },
        "order": {
            "order_number": order.order_number if order else None,
            "product_name": order.product_name if order else None,
            "product_category": order.product_category if order else None,
            "amount": order.amount if order else None,
            "order_date": order.order_date if order else None,
            "delivery_date": order.delivery_date if order else None,
            "status": order.status if order else None,
            "tracking_number": order.tracking_number if order else None,
            "is_delivered": order.is_delivered if order else None,
            "days_since_delivery": days_since_delivery,
        },
        "refund_request": {
            "reason": refund.reason if refund else None,
            "reason_category": refund.reason_category if refund else None,
            "item_condition": refund.item_condition if refund else None,
            "has_proof": refund.has_proof if refund else None,
            "status": refund.status if refund else None,
        } if refund else None,
    }


@tool("lookup_customer")
def lookup_customer(search_term: str) -> str:
    """
    Look up a customer profile from the CRM database.
    Use this tool to find customer details, order history, and refund requests.
    Input can be a customer name, email address, or order number.
    Returns full customer profile including order details and refund history.
    """
    db = SessionLocal()
    try:
        result = _get_customer_data(db, search_term)
        if "error" in result:
            return f"CRM LOOKUP FAILED: {result['error']}"

        customer = result["customer"]
        order = result["order"]
        refund = result["refund_request"]

        output = f"""
=== CRM LOOKUP RESULT ===

CUSTOMER PROFILE:
- Name: {customer['name']}
- Email: {customer['email']}
- Phone: {customer['phone']}
- Membership: {customer['membership_tier'].upper()}
- Account Since: {customer['account_created']}
- Refunds (last 12 months): {customer['refund_count_last_12_months']}
- Flagged Account: {customer['is_flagged']}

ORDER DETAILS:
- Order Number: {order['order_number']}
- Product: {order['product_name']}
- Category: {order['product_category']}
- Amount: ₹{order['amount']}
- Order Date: {order['order_date']}
- Delivery Date: {order['delivery_date']}
- Days Since Delivery: {order['days_since_delivery']} days
- Delivery Status: {order['status']}
- Item Delivered: {order['is_delivered']}

REFUND REQUEST:
- Reason: {refund['reason'] if refund else 'None on file'}
- Category: {refund['reason_category'] if refund else 'N/A'}
- Item Condition: {refund['item_condition'] if refund else 'N/A'}
- Has Proof: {refund['has_proof'] if refund else 'N/A'}
- Current Status: {refund['status'] if refund else 'N/A'}

=========================
"""
        return output.strip()

    except Exception as e:
        return f"CRM LOOKUP ERROR: {str(e)}"
    finally:
        db.close()