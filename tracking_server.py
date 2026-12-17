
import os
import math
import time
import sqlite3
import secrets

from pathlib import Path
from datetime import datetime, timezone
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from flask_limiter import Limiter


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

MAPTILER_API_KEY = os.getenv(
    "MAPTILER_API_KEY", ""
).strip()

DB_PATH = BASE_DIR / "tracking.db"

SESSION_DURATION = 30 * 60
STALE_AFTER = 60

SESSION_API_KEY = os.getenv("SESSION_API_KEY", "").strip()
PUBLIC_TRACKING_URL = os.getenv(
    "PUBLIC_TRACKING_URL", "http://127.0.0.1:5000"
).rstrip("/")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096

limiter = Limiter(
    key_func=lambda: "safeher-global",
    app=app,
    default_limits=["600 per minute"],
    storage_uri="memory://"
)

print("MapTiler key loaded:", bool(MAPTILER_API_KEY))


# ==========================================
# DATABASE
# ==========================================

def get_db():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


def init_db():

    with get_db() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS safeher_sessions_v2 (
                session_id TEXT PRIMARY KEY,
                owner_token TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL,
                expires_at REAL NOT NULL,
                active INTEGER DEFAULT 1
            )
        """)

        conn.commit()


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def valid_coordinates(latitude, longitude):

    try:

        latitude = float(latitude)
        longitude = float(longitude)

        return (
            math.isfinite(latitude)
            and math.isfinite(longitude)
            and -90 <= latitude <= 90
            and -180 <= longitude <= 180
        )

    except (TypeError, ValueError):

        return False


def get_session(session_id):

    if not isinstance(session_id, str) or not session_id:
        return None

    with get_db() as conn:

        return conn.execute("""
            SELECT * FROM safeher_sessions_v2
            WHERE session_id = ?
        """, (session_id,)).fetchone()


def session_status(session):

    now = time.time()

    if not session["active"]:
        return "stopped"

    if now >= session["expires_at"]:
        return "expired"

    if now - session["updated_at"] > STALE_AFTER:
        return "stale"

    return "active"


def authorized(session, owner_token):

    if not session or not isinstance(owner_token, str):
        return False

    return secrets.compare_digest(
        session["owner_token"].encode("utf-8"),
        owner_token.encode("utf-8")
    )


def get_owner_token(data):

    return (
        data.get("owner_token")
        or request.headers.get("X-Owner-Token")
        or ""
    )


# ==========================================
# PRIVACY AND SECURITY HEADERS
# ==========================================

@app.after_request
def security_headers(response):

    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate"
    )

    response.headers["Pragma"] = "no-cache"

    response.headers["X-Content-Type-Options"] = (
        "nosniff"
    )

    response.headers["Referrer-Policy"] = (
        "strict-origin"
    )

    response.headers["X-Frame-Options"] = "DENY"

    return response


# ==========================================
# HOME / SERVER STATUS
# ==========================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "system": "SafeHer AI",
        "service": "Live Tracking Server",
        "status": "Running",
        "maptiler_configured": bool(MAPTILER_API_KEY)
    })


# ==========================================
# CREATE TRACKING SESSION
# ==========================================

@app.route("/create_session", methods=["POST"])
@limiter.limit("10 per minute")
def create_session():

    supplied_key = request.headers.get("X-Session-Key", "")
    if not SESSION_API_KEY or not secrets.compare_digest(
        supplied_key.encode("utf-8"), SESSION_API_KEY.encode("utf-8")
    ):
        return jsonify({
            "success": False,
            "error": "Unauthorized session creation"
        }), 403

    cleanup_expired_sessions()

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "JSON object required"}), 400

    latitude = data.get("latitude")
    longitude = data.get("longitude")

    if not valid_coordinates(latitude, longitude):

        return jsonify({
            "success": False,
            "error": "Invalid GPS coordinates"
        }), 400

    latitude = float(latitude)
    longitude = float(longitude)

    session_id = secrets.token_urlsafe(32)
    owner_token = secrets.token_urlsafe(32)

    now = time.time()
    expires_at = now + SESSION_DURATION

    with get_db() as conn:

        conn.execute("""
            INSERT INTO safeher_sessions_v2 (
                session_id,
                owner_token,
                latitude,
                longitude,
                created_at,
                updated_at,
                expires_at,
                active
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id,
            owner_token,
            latitude,
            longitude,
            now,
            now,
            expires_at,
            1
        ))

        conn.commit()

    tracking_path = f"/track/{session_id}"

    return jsonify({
        "success": True,
        "session_id": session_id,
        "owner_token": owner_token,
        "tracking_path": tracking_path,
        "tracking_url": (
            f"{PUBLIC_TRACKING_URL}{tracking_path}"
        ),
        "expires_in": SESSION_DURATION,
        "status": "active"
    })


# ==========================================
# UPDATE GPS LOCATION
# ==========================================

@app.route("/update_location", methods=["POST"])
def update_location():

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "JSON object required"}), 400

    session_id = data.get("session_id")
    owner_token = get_owner_token(data)

    latitude = data.get("latitude")
    longitude = data.get("longitude")

    if not isinstance(session_id, str) or not session_id:

        return jsonify({
            "success": False,
            "error": "Session ID required"
        }), 400

    session = get_session(session_id)

    if not session:

        return jsonify({
            "success": False,
            "error": "Session not found"
        }), 404

    if not authorized(session, owner_token):

        return jsonify({
            "success": False,
            "error": "Unauthorized location update"
        }), 403

    status = session_status(session)

    if status in ("expired", "stopped"):

        return jsonify({
            "success": False,
            "error": "Tracking session is no longer active",
            "status": status
        }), 410

    if not valid_coordinates(latitude, longitude):

        return jsonify({
            "success": False,
            "error": "Invalid GPS coordinates"
        }), 400

    now = time.time()

    with get_db() as conn:

        result = conn.execute("""
            UPDATE safeher_sessions_v2
            SET latitude = ?,
                longitude = ?,
                updated_at = ?
            WHERE session_id = ?
              AND active = 1
              AND expires_at > ?
        """, (
            float(latitude),
            float(longitude),
            now,
            session_id,
            now
        ))

        if result.rowcount == 0:

            return jsonify({
                "success": False,
                "error": "Session is no longer active"
            }), 410

        conn.commit()

    return jsonify({
        "success": True,
        "status": "active",
        "message": "Location updated successfully",
        "updated_at": now
    })


# ==========================================
# GET CURRENT LOCATION
# ==========================================

@app.route("/location/<session_id>", methods=["GET"])
def location(session_id):

    session = get_session(session_id)

    if not session:

        return jsonify({
            "success": False,
            "error": "Tracking session not found"
        }), 404

    status = session_status(session)

    if status in ("expired", "stopped"):

        return jsonify({
            "success": False,
            "status": status,
            "active": False,
            "message": "Tracking has ended"
        }), 410

    now = time.time()

    age = max(
        0,
        int(now - session["updated_at"])
    )

    updated_iso = datetime.fromtimestamp(
        session["updated_at"],
        tz=timezone.utc
    ).isoformat()

    return jsonify({
        "success": True,
        "session_id": session_id,

        "latitude": session["latitude"],
        "longitude": session["longitude"],

        "lat": session["latitude"],
        "lon": session["longitude"],

        "status": status,
        "active": True,
        "stale": status == "stale",

        "updated_at": session["updated_at"],
        "last_updated": updated_iso,
        "updated_at_ms": int(session["updated_at"] * 1000),
        "updated_at_iso": updated_iso,
        "age_seconds": age,
        "seconds_ago": age,

        "expires_in": max(
            0,
            int(session["expires_at"] - now)
        )
    })


# ==========================================
# LIVE TRACKING MAP
# ==========================================

@app.route("/track/<session_id>", methods=["GET"])
def track(session_id):

    session = get_session(session_id)

    if not session:

        return "Tracking session not found.", 404

    status = session_status(session)

    if status in ("expired", "stopped"):
        return "This tracking session has ended.", 410

    return render_template(
        "live_map.html",
        session_id=session_id,
        maptiler_key=MAPTILER_API_KEY
    )




# ==========================================
# STOP LIVE TRACKING
# ==========================================

@app.route("/stop_tracking", methods=["POST"])
def stop_tracking():

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "JSON object required"}), 400

    session_id = data.get("session_id")
    owner_token = get_owner_token(data)

    session = get_session(session_id)

    if not session:

        return jsonify({
            "success": False,
            "error": "Session not found"
        }), 404

    if not authorized(session, owner_token):

        return jsonify({
            "success": False,
            "error": "Unauthorized request"
        }), 403

    with get_db() as conn:

        conn.execute("""
            UPDATE safeher_sessions_v2
            SET active = 0
            WHERE session_id = ?
        """, (session_id,))

        conn.commit()

    return jsonify({
        "success": True,
        "status": "stopped",
        "message": "Live tracking stopped successfully"
    })


# ==========================================
# REMOVE OLD TRACKING DATA
# ==========================================

def cleanup_expired_sessions():

    with get_db() as conn:

        conn.execute("""
            DELETE FROM safeher_sessions_v2
            WHERE expires_at <= ?
               OR active = 0
        """, (time.time(),))

        conn.commit()

# =====================================
# GPS SHARING PAGE
# =====================================

@app.route("/share", methods=["GET"])
def share():
    return render_template("gps_share.html")


# ==========================================
# START SERVER
# ==========================================

if __name__ == "__main__":

    init_db()

    cleanup_expired_sessions()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
