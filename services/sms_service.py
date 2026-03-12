import os
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

def send_review_request(customer_name, phone, business_name, review_link, sms_template, from_phone=None):
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    from_number = from_phone or os.getenv("TWILIO_PHONE_NUMBER")
    if not all([account_sid, auth_token, from_number]):
        return {"success": False, "error": "Twilio credentials not configured."}
    if not review_link:
        return {"success": False, "error": "Google review link not set. Go to Settings first."}
    message_body = sms_template.format(
        customer_name=customer_name,
        business_name=business_name,
        review_link=review_link,
    )
    try:
        client = Client(account_sid, auth_token)
        message = client.messages.create(body=message_body, from_=from_number, to=phone)
        return {"success": True, "sid": message.sid}
    except TwilioRestException as e:
        return {"success": False, "error": str(e)}
