# E-Commerce Refund Policy — ShopNest Inc.
**Version:** 2.1 | **Effective Date:** January 1, 2025 | **Enforced By:** AI Refund Agent

---

## 1. ELIGIBILITY WINDOW

- **Standard Return Window:** Refund requests must be submitted within **30 days** of the delivery date.
- **Extended Window (Premium Members only):** 45 days from delivery date.
- Requests submitted after the applicable window will be **automatically denied**. No exceptions.

---

## 2. ITEM CONDITIONS

The item must meet ALL of the following conditions to qualify:

- Item must be in **original, unused condition**.
- Item must be in its **original packaging** (box, tags, wrapping intact).
- Items showing signs of use, damage caused by the customer, or missing accessories will be **denied**.
- **Hygiene products** (underwear, swimwear, earbuds, skincare) are **non-returnable** under any circumstance.

---

## 3. NON-REFUNDABLE CATEGORIES (ABSOLUTE — NO EXCEPTIONS)

The following product categories are **strictly non-refundable**:

| Category | Reason |
|----------|--------|
| Digital goods & software licenses | Delivered instantly, non-reversible |
| Downloadable content (eBooks, music, games) | Consumed on download |
| Perishable goods (food, flowers) | Cannot be restocked |
| Personalized / custom-made items | Made to order |
| Hazardous materials | Safety regulations |
| Gift cards and store credit | Policy |
| Intimate apparel & hygiene products | Health & safety |

---

## 4. VALID REFUND REASONS

Only the following reasons qualify for a refund review:

1. Item arrived **damaged or defective** (photo proof required)
2. Item received is **wrong item** (not what was ordered)
3. Item **never arrived** (tracking must show non-delivery)
4. Item is **significantly not as described** on the product page
5. **Duplicate order** placed by system error (must be reported within 48 hours)

### INVALID reasons (automatic denial):
- "Changed my mind" / buyer's remorse
- Found a cheaper price elsewhere
- Ordered the wrong size/color (customer error)
- Gift recipient didn't like it
- Item no longer needed

---

## 5. REFUND AMOUNTS

| Scenario | Refund Amount |
|----------|--------------|
| Full refund (valid reason, within window, original condition) | 100% of item price |
| Item damaged by customer | 0% — denied |
| Missing original packaging | 50% restocking fee applied (50% refund) |
| Partial order issue | Refund for affected items only |
| Shipping costs | Non-refundable unless ShopNest error |

---

## 6. PROOF REQUIREMENTS

- **Damaged/defective items:** Customer must submit photo or video evidence within **72 hours** of delivery.
- **Wrong item received:** Photo of received item required.
- **Non-delivery:** Agent must verify via order tracking system before approving.

---

## 7. REFUND PROCESSING TIME

- Approved refunds are processed within **5–7 business days**.
- Refund is issued to the **original payment method only**.
- Store credit is offered as an alternative at the customer's request.

---

## 8. ESCALATION & EDGE CASES

- The AI agent **cannot override policy** — escalation to a human supervisor is available for unresolved disputes.
- Customers who have filed **more than 3 refund requests in 12 months** are flagged for review and may be denied.
- If a customer becomes abusive or threatening, the agent must end the interaction and flag for human review.

---

## 9. AGENT DECISION RULES (INTERNAL)

> These rules govern the AI agent's decision logic. Not visible to customers.

```
IF days_since_delivery > 30 (or > 45 for Premium):
    → DENY: "Outside return window"

IF category IN non_refundable_categories:
    → DENY: "Non-refundable item category"

IF reason NOT IN valid_reasons:
    → DENY: "Invalid refund reason"

IF condition != "original" AND no proof:
    → DENY: "Item condition not met"

IF refund_count_last_12_months > 3:
    → FLAG: "Escalate to human review"

IF all above pass:
    → APPROVE: Full or partial based on condition
```

---

*ShopNest reserves the right to update this policy at any time. The version in effect at the time of purchase governs the refund eligibility.*
