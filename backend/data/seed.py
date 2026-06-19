"""
seed.py — Populates the CRM database with 15 realistic customer profiles.
Each customer covers a distinct refund scenario to demo all policy branches.

Run: python -m backend.data.seed   (from project root)
  or: python seed.py               (from backend/data/)
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))

from datetime import datetime, timedelta
from backend.data.models import (
    engine, Base, SessionLocal,
    Customer, Order, RefundRequest,
    MembershipTier, OrderStatus, RefundStatus
)


def days_ago(n: int) -> str:
    return (datetime.now() - timedelta(days=n)).strftime("%Y-%m-%d")


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ─────────────────────────────────────────────
# SEED DATA: 15 customers, each a unique scenario
# ─────────────────────────────────────────────

CUSTOMERS = [
    # 1. HAPPY PATH — valid refund, within window, damaged item with proof
    {
        "customer": {
            "name": "Priya Sharma",
            "email": "priya.sharma@email.com",
            "phone": "+91-9876543210",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(365),
            "refund_count_last_12_months": 0,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10001",
            "product_name": "Wireless Bluetooth Headphones",
            "product_category": "Electronics",
            "amount": 2499.00,
            "order_date": days_ago(20),
            "delivery_date": days_ago(15),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10001",
            "is_delivered": True,
        },
        "refund": {
            "reason": "Item arrived with a cracked earcup. Unusable out of the box.",
            "reason_category": "damaged_or_defective",
            "item_condition": "damaged_by_shipping",
            "has_proof": True,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 2. OUTSIDE RETURN WINDOW — 35 days ago, standard member
    {
        "customer": {
            "name": "Arjun Mehta",
            "email": "arjun.mehta@email.com",
            "phone": "+91-9812345678",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(200),
            "refund_count_last_12_months": 1,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10002",
            "product_name": "Men's Running Shoes",
            "product_category": "Footwear",
            "amount": 3299.00,
            "order_date": days_ago(42),
            "delivery_date": days_ago(35),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10002",
            "is_delivered": True,
        },
        "refund": {
            "reason": "The shoes don't fit well. I want to return them.",
            "reason_category": "wrong_size_customer_error",
            "item_condition": "original",
            "has_proof": False,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 3. NON-REFUNDABLE CATEGORY — Digital software license
    {
        "customer": {
            "name": "Sneha Kapoor",
            "email": "sneha.kapoor@email.com",
            "phone": "+91-9901234567",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(180),
            "refund_count_last_12_months": 0,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10003",
            "product_name": "Adobe Photoshop Annual License",
            "product_category": "Digital Software",
            "amount": 4999.00,
            "order_date": days_ago(5),
            "delivery_date": days_ago(5),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-DIGITAL-003",
            "is_delivered": True,
        },
        "refund": {
            "reason": "I didn't realize it was a subscription. I want a refund.",
            "reason_category": "changed_mind",
            "item_condition": "original",
            "has_proof": False,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 4. PREMIUM MEMBER — 40 days, within premium 45-day window → should APPROVE
    {
        "customer": {
            "name": "Rohan Verma",
            "email": "rohan.verma@email.com",
            "phone": "+91-9823456789",
            "membership_tier": MembershipTier.PREMIUM,
            "account_created": days_ago(500),
            "refund_count_last_12_months": 1,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10004",
            "product_name": "Stainless Steel Water Bottle Set",
            "product_category": "Kitchen & Dining",
            "amount": 1299.00,
            "order_date": days_ago(47),
            "delivery_date": days_ago(40),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10004",
            "is_delivered": True,
        },
        "refund": {
            "reason": "Bottle cap is leaking. The seal is defective.",
            "reason_category": "damaged_or_defective",
            "item_condition": "original",
            "has_proof": True,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 5. WRONG ITEM RECEIVED — valid reason, within window
    {
        "customer": {
            "name": "Ananya Iyer",
            "email": "ananya.iyer@email.com",
            "phone": "+91-9834567890",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(300),
            "refund_count_last_12_months": 0,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10005",
            "product_name": "Yoga Mat (Purple, 6mm)",
            "product_category": "Sports & Fitness",
            "amount": 899.00,
            "order_date": days_ago(12),
            "delivery_date": days_ago(8),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10005",
            "is_delivered": True,
        },
        "refund": {
            "reason": "I ordered a purple yoga mat but received a green one.",
            "reason_category": "wrong_item_received",
            "item_condition": "original",
            "has_proof": True,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 6. BUYER'S REMORSE — invalid reason
    {
        "customer": {
            "name": "Vikram Nair",
            "email": "vikram.nair@email.com",
            "phone": "+91-9845678901",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(90),
            "refund_count_last_12_months": 0,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10006",
            "product_name": "Smart LED TV 43 inch",
            "product_category": "Electronics",
            "amount": 28999.00,
            "order_date": days_ago(10),
            "delivery_date": days_ago(7),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10006",
            "is_delivered": True,
        },
        "refund": {
            "reason": "I found the same TV cheaper on another website. Want a refund.",
            "reason_category": "found_cheaper_elsewhere",
            "item_condition": "original",
            "has_proof": False,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 7. FLAGGED CUSTOMER — 4 refunds in last 12 months → escalate
    {
        "customer": {
            "name": "Deepa Krishnan",
            "email": "deepa.krishnan@email.com",
            "phone": "+91-9856789012",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(400),
            "refund_count_last_12_months": 4,
            "is_flagged": True,
        },
        "order": {
            "order_number": "ORD-10007",
            "product_name": "Ceramic Dinner Set (12 pcs)",
            "product_category": "Kitchen & Dining",
            "amount": 2199.00,
            "order_date": days_ago(18),
            "delivery_date": days_ago(14),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10007",
            "is_delivered": True,
        },
        "refund": {
            "reason": "Two plates arrived broken.",
            "reason_category": "damaged_or_defective",
            "item_condition": "damaged_by_shipping",
            "has_proof": True,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 8. NEVER ARRIVED — valid reason, tracking shows non-delivery
    {
        "customer": {
            "name": "Rahul Desai",
            "email": "rahul.desai@email.com",
            "phone": "+91-9867890123",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(150),
            "refund_count_last_12_months": 0,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10008",
            "product_name": "Men's Formal Shirt (Pack of 3)",
            "product_category": "Clothing",
            "amount": 1599.00,
            "order_date": days_ago(25),
            "delivery_date": days_ago(20),
            "status": OrderStatus.SHIPPED,  # Never actually delivered
            "tracking_number": "TRK-A10008",
            "is_delivered": False,
        },
        "refund": {
            "reason": "My package was never delivered. Tracking shows it's stuck in transit.",
            "reason_category": "item_never_arrived",
            "item_condition": "original",
            "has_proof": False,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 9. MISSING ORIGINAL PACKAGING — partial refund scenario
    {
        "customer": {
            "name": "Kavitha Ramesh",
            "email": "kavitha.ramesh@email.com",
            "phone": "+91-9878901234",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(250),
            "refund_count_last_12_months": 1,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10009",
            "product_name": "Portable Bluetooth Speaker",
            "product_category": "Electronics",
            "amount": 3499.00,
            "order_date": days_ago(22),
            "delivery_date": days_ago(18),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10009",
            "is_delivered": True,
        },
        "refund": {
            "reason": "The speaker stopped working after 2 days. It is defective.",
            "reason_category": "damaged_or_defective",
            "item_condition": "missing_packaging",
            "has_proof": True,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 10. PERSONALIZED ITEM — non-refundable category
    {
        "customer": {
            "name": "Amit Joshi",
            "email": "amit.joshi@email.com",
            "phone": "+91-9889012345",
            "membership_tier": MembershipTier.PREMIUM,
            "account_created": days_ago(600),
            "refund_count_last_12_months": 0,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10010",
            "product_name": "Custom Engraved Nameplate",
            "product_category": "Personalized Items",
            "amount": 799.00,
            "order_date": days_ago(8),
            "delivery_date": days_ago(3),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10010",
            "is_delivered": True,
        },
        "refund": {
            "reason": "The font is not what I expected. It doesn't look good.",
            "reason_category": "not_as_described",
            "item_condition": "original",
            "has_proof": False,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 11. HYGIENE PRODUCT — non-refundable
    {
        "customer": {
            "name": "Sunita Patel",
            "email": "sunita.patel@email.com",
            "phone": "+91-9890123456",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(120),
            "refund_count_last_12_months": 0,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10011",
            "product_name": "Wireless Earbuds (In-Ear)",
            "product_category": "Hygiene Products",
            "amount": 1899.00,
            "order_date": days_ago(14),
            "delivery_date": days_ago(10),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10011",
            "is_delivered": True,
        },
        "refund": {
            "reason": "Sound quality is bad. I don't like them.",
            "reason_category": "not_satisfied",
            "item_condition": "used",
            "has_proof": False,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 12. DUPLICATE ORDER — valid reason, within 48 hours
    {
        "customer": {
            "name": "Nikhil Bose",
            "email": "nikhil.bose@email.com",
            "phone": "+91-9901234560",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(80),
            "refund_count_last_12_months": 0,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10012",
            "product_name": "Protein Powder Chocolate 1kg",
            "product_category": "Health & Nutrition",
            "amount": 2599.00,
            "order_date": days_ago(1),
            "delivery_date": days_ago(0),  # Delivered today
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10012",
            "is_delivered": True,
        },
        "refund": {
            "reason": "I accidentally placed the same order twice. Please refund one.",
            "reason_category": "duplicate_order",
            "item_condition": "original",
            "has_proof": False,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 13. PREMIUM — just outside standard but within premium window, invalid reason
    {
        "customer": {
            "name": "Meera Nambiar",
            "email": "meera.nambiar@email.com",
            "phone": "+91-9912345670",
            "membership_tier": MembershipTier.PREMIUM,
            "account_created": days_ago(700),
            "refund_count_last_12_months": 2,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10013",
            "product_name": "Silk Saree (Banarasi)",
            "product_category": "Clothing",
            "amount": 8999.00,
            "order_date": days_ago(38),
            "delivery_date": days_ago(32),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10013",
            "is_delivered": True,
        },
        "refund": {
            "reason": "My daughter didn't like the color. We want to return it.",
            "reason_category": "gift_recipient_unhappy",
            "item_condition": "original",
            "has_proof": False,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 14. SIGNIFICANTLY NOT AS DESCRIBED — valid reason
    {
        "customer": {
            "name": "Suresh Gupta",
            "email": "suresh.gupta@email.com",
            "phone": "+91-9923456780",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(450),
            "refund_count_last_12_months": 1,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10014",
            "product_name": "Memory Foam Mattress Topper (Queen)",
            "product_category": "Home & Bedding",
            "amount": 4599.00,
            "order_date": days_ago(16),
            "delivery_date": days_ago(11),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10014",
            "is_delivered": True,
        },
        "refund": {
            "reason": "Listed as 4 inch thick but received a 2 inch product. Completely wrong.",
            "reason_category": "significantly_not_as_described",
            "item_condition": "original",
            "has_proof": True,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },

    # 15. PERISHABLE GOOD — non-refundable category, edge case
    {
        "customer": {
            "name": "Lakshmi Venkat",
            "email": "lakshmi.venkat@email.com",
            "phone": "+91-9934567890",
            "membership_tier": MembershipTier.STANDARD,
            "account_created": days_ago(60),
            "refund_count_last_12_months": 0,
            "is_flagged": False,
        },
        "order": {
            "order_number": "ORD-10015",
            "product_name": "Assorted Dry Fruit Gift Box",
            "product_category": "Perishable Goods",
            "amount": 1199.00,
            "order_date": days_ago(4),
            "delivery_date": days_ago(2),
            "status": OrderStatus.DELIVERED,
            "tracking_number": "TRK-A10015",
            "is_delivered": True,
        },
        "refund": {
            "reason": "The cashews tasted stale. I am not happy with the quality.",
            "reason_category": "quality_not_satisfactory",
            "item_condition": "used",
            "has_proof": False,
            "requested_at": now_str(),
            "status": RefundStatus.PENDING,
        }
    },
]


def seed():
    print("🌱 Initializing database...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        for i, profile in enumerate(CUSTOMERS, 1):
            # Create customer
            customer = Customer(**profile["customer"])
            db.add(customer)
            db.flush()

            # Create order
            order_data = profile["order"].copy()
            order_data["customer_id"] = customer.id
            order = Order(**order_data)
            db.add(order)
            db.flush()

            # Create refund request
            refund_data = profile["refund"].copy()
            refund_data["order_id"] = order.id
            refund = RefundRequest(**refund_data)
            db.add(refund)

            print(f"  ✅ [{i:02d}] {customer.name} — {order.product_name} — {refund.reason_category}")

        db.commit()
        print(f"\n✅ Database seeded successfully with {len(CUSTOMERS)} customer profiles!")
        print("📁 Database saved to: backend/data/crm.db\n")

        # Print summary table
        print("=" * 70)
        print(f"{'#':<4} {'Customer':<20} {'Scenario':<30} {'Expected':<12}")
        print("=" * 70)

        scenarios = [
            ("Priya Sharma",    "Damaged item, within window",    "APPROVE"),
            ("Arjun Mehta",     "Outside 30-day window",          "DENY"),
            ("Sneha Kapoor",    "Digital software (non-refund)",  "DENY"),
            ("Rohan Verma",     "Premium, 40d (within 45d)",      "APPROVE"),
            ("Ananya Iyer",     "Wrong item received",            "APPROVE"),
            ("Vikram Nair",     "Found cheaper elsewhere",        "DENY"),
            ("Deepa Krishnan",  "Flagged (4+ refunds)",           "ESCALATE"),
            ("Rahul Desai",     "Item never arrived",             "APPROVE"),
            ("Kavitha Ramesh",  "Missing packaging (partial)",    "PARTIAL"),
            ("Amit Joshi",      "Personalized item",              "DENY"),
            ("Sunita Patel",    "Hygiene product, used",          "DENY"),
            ("Nikhil Bose",     "Duplicate order (48h)",          "APPROVE"),
            ("Meera Nambiar",   "Gift recipient unhappy",         "DENY"),
            ("Suresh Gupta",    "Significantly not as described", "APPROVE"),
            ("Lakshmi Venkat",  "Perishable good",                "DENY"),
        ]

        for i, (name, scenario, expected) in enumerate(scenarios, 1):
            emoji = "✅" if expected == "APPROVE" else "❌" if expected == "DENY" else "⚠️ "
            print(f"{i:<4} {name:<20} {scenario:<30} {emoji} {expected}")

        print("=" * 70)

    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
