import os
from twilio.rest import Client
from twilio.http.http_client import TwilioHttpClient

def send_alert(number, message):
    try:
        client = Client(os.environ['TWILIO_ACCOUNT_SID'], os.environ['TWILIO_AUTH_TOKEN'], http_client=TwilioHttpClient(timeout=10))
        result = client.messages.create(from_=os.environ['TWILIO_WHATSAPP_FROM'], to='whatsapp:'+number, body=message)
        ok = result.status not in ('failed','undelivered','canceled')
        return ok, f'Provider status: {result.status} (not confirmation of delivery)'
    except Exception as exc:
        return False, f'Submission failed ({type(exc).__name__}, code {getattr(exc,"code","unknown")})'
