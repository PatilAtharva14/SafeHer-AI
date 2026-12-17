
import streamlit as st
import sqlite3
import json
import re
import os
import math
import time
import requests

from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from urllib.parse import urlencode, urlsplit

from live_tracker import (
    check_server,
    stop_live_tracking,
)

DB = Path(__file__).with_name("emergency_contacts.db")

load_dotenv(Path(__file__).with_name(".env"))


def render():

    st.header("🚨 Emergency SOS")

    st.caption(
        "Academic prototype. In an emergency call 112. "
        "Do not rely solely on this application."
    )

    # ==========================================
    # SESSION STATE
    # ==========================================

    if "tracking_session" not in st.session_state:
        st.session_state.tracking_session = None

    # ==========================================
    # DATABASE
    # ==========================================

    with sqlite3.connect(DB) as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS profile (
                id INTEGER PRIMARY KEY,
                name TEXT,
                contacts TEXT
            )
        """)

        row = db.execute(
            "SELECT name, contacts FROM profile WHERE id=1"
        ).fetchone()

    name, contacts = (
        (row[0], json.loads(row[1]))
        if row else ("", [])
    )

    # ==========================================
    # MANAGE TRUSTED CONTACTS
    # ==========================================

    with st.expander(
        "👥 Manage Trusted Contacts",
        expanded=not contacts
    ):

        with st.form("sos_contacts"):

            new_name = st.text_input(
                "Your name",
                name
            )

            numbers = [
                st.text_input(
                    f"WhatsApp Contact {i+1}",
                    contacts[i] if i < len(contacts) else "",
                    key=f"sos_phone_{i}",
                    placeholder="+91XXXXXXXXXX"
                )
                for i in range(5)
            ]

            consent = st.checkbox(
                "These contacts have agreed to receive "
                "emergency alerts."
            )

            if st.form_submit_button("Save Contacts"):

                clean = [
                    n.strip().replace(" ", "")
                    for n in numbers
                    if n.strip()
                ]

                valid_numbers = all(
                    re.fullmatch(r"\+[1-9]\d{7,14}", n)
                    for n in clean
                )

                if (
                    not new_name.strip()
                    or not clean
                    or not consent
                    or not valid_numbers
                    or len(set(clean)) != len(clean)
                ):

                    st.error(
                        "Enter your name, valid unique "
                        "phone numbers and confirm consent."
                    )

                else:

                    with sqlite3.connect(DB) as db:

                        db.execute(
                            "INSERT OR REPLACE INTO profile "
                            "VALUES (1, ?, ?)",
                            (
                                new_name.strip(),
                                json.dumps(clean)
                            )
                        )

                    st.rerun()

    if not contacts:
        st.warning("Please add trusted contacts first.")
        return

    st.success(
        f"{len(contacts)} trusted contacts configured."
    )

    # ==========================================
    # SERVER STATUS
    # ==========================================

    server_online = check_server()

    if server_online:
        st.success("🟢 Tracking Server Online")
    else:
        st.warning(
            "Tracking server offline. "
            "Static location alerts are still available."
        )

    # ==========================================
    # GPS LOCATION
    # ==========================================

    try:
        from streamlit_js_eval import get_geolocation
        loc = get_geolocation()

    except Exception:
        loc = None

    coords = loc.get("coords") if isinstance(loc, dict) else None
    coords = coords if isinstance(coords, dict) else {}
    lat = coords.get("latitude")
    lon = coords.get("longitude")
    now = time.time()
    fresh = (
        type(lat) in (int, float) and type(lon) in (int, float)
        and math.isfinite(lat) and math.isfinite(lon)
        and -90 <= lat <= 90 and -180 <= lon <= 180
    )
    if fresh:
        # Do not renew the age of an unchanged component result on rerun.
        stamp = loc.get("timestamp")
        signature = (lat, lon, stamp)
        if st.session_state.get("gps_signature") != signature:
            st.session_state.gps_signature = signature
            captured = now
            if type(stamp) in (int, float) and math.isfinite(stamp):
                captured = min(now, stamp / 1000 if stamp > 1e12 else stamp)
            st.session_state.last_gps = (lat, lon, captured)

    cached = st.session_state.get("last_gps")
    valid = bool(cached and 0 <= now - cached[2] <= 120)
    if valid:
        lat, lon, captured = cached
        st.success("📍 Browser location captured")
        st.caption(f"Latitude: {lat:.6f} | Longitude: {lon:.6f} | Last fix: {int(now-captured)}s ago")
    else:
        st.warning("GPS unavailable or older than 2 minutes. Allow location access and refresh before a test.")

    # ==========================================
    # WHATSAPP CONFIGURATION
    # ==========================================

    configured = all(
        os.getenv(key)
        for key in (
            "META_ACCESS_TOKEN",
            "META_PHONE_NUMBER_ID",
            "META_API_VERSION"
        )
    )

    test = st.checkbox(
        "Demo mode — no WhatsApp messages sent",
        value=True
    )

    if not configured and not test:
        st.warning("Configure WhatsApp credentials in .env")

    # ==========================================
    # SOS BUTTON
    # ==========================================

    left, center, right = st.columns([1, 1, 1])

    if center.button(
        "🚨 SOS",
        type="primary",
        use_container_width=True,
        disabled=(
            not (test or configured)
            or st.session_state.tracking_session is not None
        ),
        key="send_sos"
    ):

        tracking = None

        if valid and server_online:

            try:
                base = os.getenv("TRACKING_SERVER_URL", "http://127.0.0.1:5000").strip().rstrip("/")
                key = os.getenv("SESSION_API_KEY", "").strip()
                if not key:
                    raise ValueError("SESSION_API_KEY is missing")
                response = requests.post(
                    f"{base}/create_session",
                    json={"latitude": lat, "longitude": lon},
                    headers={"X-Session-Key": key}, timeout=10
                )
                if response.status_code != 200:
                    st.error(f"Tracking session creation failed: HTTP {response.status_code}")
                else:
                    result = response.json()
                    if result.get("success") and all(result.get(k) for k in ("session_id", "owner_token", "tracking_url")):
                        tracking = result
                    else:
                        st.error("Tracking server returned an incomplete session.")
            except (requests.RequestException, ValueError) as exc:
                st.error(f"Tracking session request failed ({type(exc).__name__}). Check server configuration.")

        if tracking:

            st.session_state.tracking_session = tracking

            link = tracking["tracking_url"]

            location_message = (
                f"Tracking page: {link}\n"
                f"Initial location captured {int(now-captured)} seconds before SOS. "
                "Shows last reported location. "
                "Continuous updates require GPS sharing."
            )

        elif valid:

            link = (
                f"https://maps.google.com/?q={lat},{lon}"
            )

            location_message = (
                f"Last captured location ({int(now-captured)} seconds old): {link}"
            )

        else:

            location_message = (
                "Location unavailable. Please call me."
            )

        alert_time = datetime.now(
            timezone.utc
        ).isoformat(timespec="seconds")

        msg = (
            f"🚨 EMERGENCY SOS - SAFEHER AI\n\n"
            f"{name} needs immediate assistance.\n"
            f"Please contact them immediately.\n\n"
            f"Alert Time: {alert_time}\n\n"
            f"{location_message}"
        )

        if test:

            st.info(
                "Demo mode: No WhatsApp messages sent."
            )

            st.session_state.sos_demo_message = msg
            st.code(msg)

        else:

            from meta_whatsapp import send_alert

            def safe_send(number):
                try:
                    return send_alert(number, msg)
                except Exception:
                    return False, "Alert submission failed"

            with st.spinner("Submitting emergency alerts..."):

                with ThreadPoolExecutor(
                    max_workers=5
                ) as pool:

                    results = list(
                        pool.map(safe_send, contacts)
                    )

            for number, (ok, status) in zip(
                contacts,
                results
            ):

                if ok:
                    st.success(f"{number}: {status}")
                else:
                    st.error(f"{number}: {status}")

    # ==========================================
    # TRACKING SESSION PANEL
    # ==========================================

    tracking = st.session_state.tracking_session

    if tracking:

        st.divider()

        st.subheader("📡 Emergency Location Tracking")

        st.info(
            "Tracking session created. Open the GPS sharing "
            "page to start continuous location updates."
        )

        st.code(tracking["tracking_url"])

        st.link_button(
            "🗺️ Open Recipient Tracking Map",
            tracking["tracking_url"],
            use_container_width=True
        )

        sender_fragment = urlencode({
            "session_id": tracking["session_id"],
            "owner_token": tracking["owner_token"]
        })

        # Use the same public origin as the recipient tracking link.
        public_base = os.getenv("PUBLIC_TRACKING_URL", "").strip().rstrip("/")
        if not public_base:
            parsed = urlsplit(tracking["tracking_url"])
            public_base = f"{parsed.scheme}://{parsed.netloc}"

        sender_url = f"{public_base}/share#{sender_fragment}"

        st.link_button(
            "📍 Open My GPS Sharing Page",
            sender_url,
            use_container_width=True
        )

        st.caption(
            "Keep the GPS sharing page open. "
            "The session expires after 30 minutes."
        )

        if st.button(
            "🛑 Stop Tracking",
            use_container_width=True
        ):

            stopped = stop_live_tracking(
                tracking["session_id"],
                tracking["owner_token"]
            )

            if stopped:

                st.session_state.tracking_session = None
                st.rerun()

            else:

                st.error(
                    "Unable to confirm tracking stopped. "
                    "Check the tracking server."
                )

        if st.button("Clear expired session from dashboard"):
            st.session_state.tracking_session = None
            st.rerun()
