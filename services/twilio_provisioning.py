import os
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

def provision_phone_number(area_code: str = None) -> dict:
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    if not all([account_sid, auth_token]):
        return {"success": False, "error": "Twilio credentials not configured in .env"}
    client = Client(account_sid, auth_token)
    try:
        search_params = {"sms_enabled": True}
        if area_code:
            search_params["area_code"] = area_code
        available = client.available_phone_numbers("US").local.list(limit=1, **search_params)
        if not available and area_code:
            available = client.available_phone_numbers("US").local.list(limit=1, sms_enabled=True)
        if not available:
            return {"success": False, "error": "No available phone numbers found"}
        number = client.incoming_phone_numbers.create(phone_number=available[0].phone_number)
        return {"success": True, "phone_number": number.phone_number, "sid": number.sid}
    except TwilioRestException as e:
        return {"success": False, "error": str(e)}

def release_phone_number(number_sid: str) -> bool:
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    try:
        client = Client(account_sid, auth_token)
        client.incoming_phone_numbers(number_sid).delete()
        return True
    except TwilioRestException:
        return False
