
import time
import requests

from live_tracker import (
    create_tracking_session,
    update_live_location,
    stop_live_tracking
)


def check_backend(session_id):

    try:
        response = requests.get(
            f"http://127.0.0.1:5000/location/{session_id}",
            timeout=10
        )

        print("\nBackend Location Response:")
        print("Status Code:", response.status_code)
        print(response.text)

    except requests.RequestException as e:
        print("Backend request failed:", e)


# Create simulated tracking session
session = create_tracking_session(18.5196, 73.8553)

if not session:
    raise SystemExit("Session creation failed")


try:

    print("\nTracking session created successfully!")

    print("\nOpen this link on your mobile:")
    print(session["tracking_url"])

    # Check initial backend coordinates
    check_backend(session["session_id"])

    input("\nPress Enter when the mobile map is open...")

    locations = [
        (18.5196, 73.8553),
        (18.5284, 73.8743),
        (18.5362, 73.8939)
    ]

    print("\nStarting simulated movement...\n")

    for i, (lat, lon) in enumerate(locations, start=1):

        success = update_live_location(
            session["session_id"],
            session["owner_token"],
            lat,
            lon
        )

        print(f"\nLocation {i}: {lat}, {lon}")
        print(f"Update successful: {success}")

        # Verify coordinates stored by backend
        check_backend(session["session_id"])

        print("-" * 40)

        time.sleep(15)

    print("\nMovement simulation completed.")

    input("\nPress Enter to stop tracking...")


finally:

    stopped = stop_live_tracking(
        session["session_id"],
        session["owner_token"]
    )

    print(f"\nTracking stopped: {stopped}")
