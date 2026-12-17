
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))


def send_alert(number, message):

    token = os.getenv("META_ACCESS_TOKEN")
    phone_id = os.getenv("META_PHONE_NUMBER_ID")
    version = os.getenv("META_API_VERSION", "v25.0")

    if not token or not phone_id:
        return False, "Meta API credentials missing."

    url = (
        f"https://graph.facebook.com/"
        f"{version}/{phone_id}/messages"
    )

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": number.lstrip("+"),
        "type": "text",
        "text": {
            "preview_url": False,
            "body": message
        }
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=15
        )

        result = response.json()

        if response.ok and result.get("messages"):
            return True, "Message submitted to WhatsApp."

        error = result.get("error", {})
        return False, (
            f"Error {error.get('code')}: "
            f"{error.get('message', 'Unknown error')}"
        )

    except requests.RequestException:
        return False, "Network or API connection failed."

    except ValueError:
        return False, "Invalid API response."
