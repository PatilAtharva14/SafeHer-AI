
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

TRACKING_SERVER = os.getenv(
    "TRACKING_SERVER_URL",
    "http://127.0.0.1:5000"
).rstrip("/")

PUBLIC_TRACKING_URL = os.getenv(
    "PUBLIC_TRACKING_URL",
    TRACKING_SERVER
).rstrip("/")

SESSION_API_KEY = os.getenv(
    "SESSION_API_KEY", ""
).strip()


# ==========================================
# CHECK SERVER STATUS
# ==========================================

def check_server():
    try:
        response = requests.get(
            TRACKING_SERVER,
            timeout=5
        )
        return response.status_code == 200

    except requests.RequestException:
        return False


# ==========================================
# CREATE LIVE TRACKING SESSION
# ==========================================

def create_tracking_session(latitude, longitude):

    try:
        response = requests.post(
            f"{TRACKING_SERVER}/create_session",
            headers={
                "X-Session-Key": SESSION_API_KEY
            },
            json={
                "latitude": latitude,
                "longitude": longitude
            },
            timeout=10
        )

        response.raise_for_status()
        data = response.json()

        if data.get("success"):

            data["tracking_url"] = (
                PUBLIC_TRACKING_URL
                + data["tracking_path"]
            )

            return data

        return None

    except (requests.RequestException, ValueError):
        return None


# ==========================================
# UPDATE GPS LOCATION
# ==========================================

def update_live_location(
    session_id,
    owner_token,
    latitude,
    longitude
):

    try:
        response = requests.post(
            f"{TRACKING_SERVER}/update_location",
            headers={
                "X-Owner-Token": owner_token
            },
            json={
                "session_id": session_id,
                "latitude": latitude,
                "longitude": longitude
            },
            timeout=10
        )

        return response.ok

    except requests.RequestException:
        return False


# ==========================================
# STOP LIVE TRACKING
# ==========================================

def stop_live_tracking(session_id, owner_token):

    try:
        response = requests.post(
            f"{TRACKING_SERVER}/stop_tracking",
            headers={
                "X-Owner-Token": owner_token
            },
            json={
                "session_id": session_id
            },
            timeout=10
        )

        return response.ok

    except requests.RequestException:
        return False
