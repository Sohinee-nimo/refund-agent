"""
policy_tool.py — Policy Validation Tool
Used by the Policy Agent to check if a refund request
is valid according to refund_policy.md rules.
"""

import os
from crewai.tools import tool

# Load policy document once at module level
_POLICY_PATH = os.path.join(os.path.dirname(__file__), "../data/refund_policy.md")

def _load_policy() -> str:
    try:
        with open(_POLICY_PATH, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Policy document not found."

POLICY_TEXT = _load_policy()

# Non-refundable categories (from policy)
NON_REFUNDABLE_CATEGORIES = [
    "digital software",
    "digital goods",
    "downloadable content",
    "ebooks",
    "perishable goods",
    "perishable",
    "personalized items",
    "personalized",
    "custom-made",
    "hazardous materials",
    "gift cards",
    "store credit",
    "hygiene products",
    "intimate apparel",
]

# Valid refund reasons (from policy)
VALID_REASON_CATEGORIES = [
    "damaged_or_defective",
    "wrong_item_received",
    "item_never_arrived",
    "significantly_not_as_described",
    "duplicate_order",
]

# Invalid refund reasons (from policy)
INVALID_REASON_CATEGORIES = [
    "changed_mind",
    "found_cheaper_elsewhere",
    "wrong_size_customer_error",
    "gift_recipient_unhappy",
    "not_satisfied",
    "not_as_expected",
    "quality_not_satisfactory",
    "buyer_remorse",
]


def _check_return_window(days_since_delivery: int, membership_tier: str) -> dict:
    """Check if request is within the return window."""
    max_days = 45 if membership_tier.lower() == "premium" else 30
    within_window = days_since_delivery <= max_days
    return {
        "within_window": within_window,
        "days_since_delivery": days_since_delivery,
        "max_days_allowed": max_days,
        "membership_tier": membership_tier,
    }


def _check_category(product_category: str) -> dict:
    """Check if product category is refundable."""
    category_lower = product_category.lower()
    is_non_refundable = any(
        nr in category_lower for nr in NON_REFUNDABLE_CATEGORIES
    )
    return {
        "is_refundable_category": not is_non_refundable,
        "product_category": product_category,
    }


def _check_reason(reason_category: str) -> dict:
    """Check if refund reason is valid per policy."""
    is_valid = reason_category.lower() in VALID_REASON_CATEGORIES
    is_invalid = reason_category.lower() in INVALID_REASON_CATEGORIES
    return {
        "is_valid_reason": is_valid,
        "is_explicitly_invalid": is_invalid,
        "reason_category": reason_category,
    }


def _check_flagged(refund_count: int, is_flagged: bool) -> dict:
    """Check if customer should be escalated."""
    needs_escalation = is_flagged or refund_count > 3
    return {
        "needs_escalation": needs_escalation,
        "refund_count_last_12_months": refund_count,
        "is_flagged": is_flagged,
    }


def _check_condition(item_condition: str, has_proof: bool, reason_category: str) -> dict:
    """Check item condition and proof requirements."""
    needs_proof = reason_category in ["damaged_or_defective", "wrong_item_received"]
    proof_satisfied = not needs_proof or has_proof
    missing_packaging = item_condition == "missing_packaging"
    is_used = item_condition == "used"

    return {
        "item_condition": item_condition,
        "has_proof": has_proof,
        "proof_required": needs_proof,
        "proof_satisfied": proof_satisfied,
        "missing_packaging": missing_packaging,
        "is_used_item": is_used,
    }


@tool("check_policy")
def check_policy(
    days_since_delivery: int,
    membership_tier: str,
    product_category: str,
    reason_category: str,
    item_condition: str,
    has_proof: bool,
    refund_count_last_12_months: int,
    is_flagged: bool,
    order_amount: float,
) -> str:
    """
    Validate a refund request against the ShopNest refund policy.
    Use this tool after looking up the customer to determine if their
    refund request is valid. Returns a detailed policy decision with reasoning.

    Parameters:
    - days_since_delivery: number of days since item was delivered
    - membership_tier: 'standard' or 'premium'
    - product_category: category of the product (e.g. 'Electronics')
    - reason_category: reason code for the refund request
    - item_condition: 'original', 'missing_packaging', 'used', 'damaged_by_shipping'
    - has_proof: whether customer has submitted proof (photo/video)
    - refund_count_last_12_months: number of refunds in past 12 months
    - is_flagged: whether account is flagged
    - order_amount: original order amount in INR
    """

    violations = []
    warnings = []
    refund_percentage = 100

    # Rule 1: Check escalation first
    flag_check = _check_flagged(refund_count_last_12_months, is_flagged)
    if flag_check["needs_escalation"]:
        return f"""
=== POLICY CHECK RESULT ===

DECISION: ⚠️ ESCALATE TO HUMAN

REASON: Customer account requires human review.
- Refunds in last 12 months: {refund_count_last_12_months}
- Account flagged: {is_flagged}

POLICY RULE: Customers with more than 3 refund requests in 12 months
are flagged for review and require human supervisor approval.

REFUND AMOUNT: Cannot be determined — pending human review
RECOMMENDED ACTION: Escalate to human supervisor immediately.

===========================
""".strip()

    # Rule 2: Check return window
    window_check = _check_return_window(days_since_delivery, membership_tier)
    if not window_check["within_window"]:
        violations.append(
            f"Outside return window: {days_since_delivery} days since delivery "
            f"(max {window_check['max_days_allowed']} days for {membership_tier} members)"
        )

    # Rule 3: Check non-refundable category
    category_check = _check_category(product_category)
    if not category_check["is_refundable_category"]:
        violations.append(
            f"Non-refundable product category: '{product_category}' — "
            f"this category is strictly excluded from refunds per policy Section 3"
        )

    # Rule 4: Check reason validity
    reason_check = _check_reason(reason_category)
    if reason_check["is_explicitly_invalid"]:
        violations.append(
            f"Invalid refund reason: '{reason_category}' — "
            f"this reason is explicitly listed as non-qualifying per policy Section 4"
        )
    elif not reason_check["is_valid_reason"]:
        violations.append(
            f"Unrecognized refund reason: '{reason_category}' — "
            f"does not match any valid reason in policy Section 4"
        )

    # Rule 5: Check item condition and proof
    condition_check = _check_condition(item_condition, has_proof, reason_category)
    if condition_check["is_used_item"]:
        violations.append(
            "Item condition: Used/opened — refunds require item in original unused condition"
        )
    if not condition_check["proof_satisfied"]:
        violations.append(
            "Missing proof: Damaged/defective or wrong item claims require "
            "photo or video evidence within 72 hours of delivery"
        )
    if condition_check["missing_packaging"]:
        warnings.append(
            "Missing original packaging — 50% restocking fee applies per policy Section 5"
        )
        refund_percentage = 50

    # Final decision
    if violations:
        decision = "❌ DENY"
        refund_amount = 0.0
        primary_reason = violations[0]
    elif warnings:
        decision = "⚠️ PARTIAL APPROVE"
        refund_amount = round(order_amount * (refund_percentage / 100), 2)
        primary_reason = warnings[0]
    else:
        decision = "✅ APPROVE"
        refund_amount = order_amount
        primary_reason = "All policy conditions satisfied"

    violations_text = "\n".join([f"  ❌ {v}" for v in violations]) if violations else "  None"
    warnings_text = "\n".join([f"  ⚠️  {w}" for w in warnings]) if warnings else "  None"

    return f"""
=== POLICY CHECK RESULT ===

DECISION: {decision}

PRIMARY REASON: {primary_reason}

POLICY VIOLATIONS:
{violations_text}

POLICY WARNINGS:
{warnings_text}

CHECKS PERFORMED:
  Return Window: {days_since_delivery}d since delivery, max {window_check['max_days_allowed']}d → {'✅ Pass' if window_check['within_window'] else '❌ Fail'}
  Product Category: {product_category} → {'✅ Refundable' if category_check['is_refundable_category'] else '❌ Non-refundable'}
  Refund Reason: {reason_category} → {'✅ Valid' if reason_check['is_valid_reason'] else '❌ Invalid'}
  Item Condition: {item_condition} → {'✅ Acceptable' if not condition_check['is_used_item'] else '❌ Used/opened'}
  Proof Submitted: {has_proof} → {'✅ Satisfied' if condition_check['proof_satisfied'] else '❌ Required but missing'}
  Account Standing: {refund_count_last_12_months} refunds, flagged={is_flagged} → ✅ OK

REFUND AMOUNT: ₹{refund_amount} ({refund_percentage}% of ₹{order_amount})

===========================
""".strip()