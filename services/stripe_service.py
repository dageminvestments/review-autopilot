import os
import stripe

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

PLANS = {
    "starter": {"name": "Starter", "price_id": os.getenv("STRIPE_STARTER_PRICE_ID", ""), "sms_limit": 100, "price": 49},
    "growth": {"name": "Growth", "price_id": os.getenv("STRIPE_GROWTH_PRICE_ID", ""), "sms_limit": 500, "price": 99},
    "pro": {"name": "Pro", "price_id": os.getenv("STRIPE_PRO_PRICE_ID", ""), "sms_limit": 99999, "price": 199},
}

def create_checkout_session(tenant_id, email, plan, success_url, cancel_url):
    plan_data = PLANS.get(plan)
    if not plan_data:
        raise ValueError(f"Unknown plan: {plan}")
    if not plan_data["price_id"] or plan_data["price_id"] == "price_placeholder":
        raise ValueError(f"Stripe not configured yet. Add real price IDs to .env to enable billing.")
    session = stripe.checkout.Session.create(
        customer_email=email,
        payment_method_types=["card"],
        line_items=[{"price": plan_data["price_id"], "quantity": 1}],
        mode="subscription",
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={"tenant_id": str(tenant_id), "plan": plan},
    )
    return session.url

def construct_webhook_event(payload, sig_header):
    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET", "")
    return stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
