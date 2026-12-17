# SafeHer AI

**Women Safety & Emergency Assistance System**

SafeHer AI is an academic prototype that combines emergency SOS alerts, WhatsApp messaging, browser-based GPS sharing and illustrative safety-aware route planning to help users communicate with trusted contacts during emergencies.

## Key Features

- One-click SOS interface and management of up to five trusted contacts.
- WhatsApp Cloud API integration for emergency notifications and tracking links.
- Browser-based GPS sharing with start/stop controls and tracking status.
- Safety-aware route suggestions using sample crime data for Pune.
- Demo mode for testing without sending WhatsApp messages.
- Time-limited tracking sessions, API authentication and rate limiting.

## Technology Stack

| Component | Technology |
| --- | --- |
| Language | Python |
| Frontend | Streamlit |
| Backend | Flask |
| Database | SQLite |
| Messaging | WhatsApp Cloud API |
| Mapping | Folium, OpenStreetMap, MapTiler |
| Location | Browser Geolocation API |
| Public access for testing | Cloudflare Tunnel |

## System Workflow

1. Configure trusted emergency contacts.
2. Grant browser location permission and activate SOS.
3. The backend creates a tracking session when location is available.
4. In configured live mode, WhatsApp alerts share the tracking link with trusted contacts.
5. The user enables continuous GPS sharing; recipients can view the last reported location.
6. Sharing stops when the user stops it or the session expires.

## Prototype Screenshots

Actual prototype screenshots are shown below. Personal information, coordinates and tracking URLs have been redacted where necessary.

### Dashboard
![SafeHer AI dashboard](screenshots/dashboard.png)

### Emergency SOS Button
![Emergency SOS interface in demo mode](screenshots/sos.png)

### WhatsApp Emergency Alert
<img src="screenshots/whatsapp_alert.png" alt="WhatsApp SOS notification" width="320">

### Live GPS Sharing
![GPS sharing status and controls](screenshots/live_tracking.png)

### Safe Route Planner
![Illustrative route analysis using sample data](screenshots/route_planner.png)

### Pune Safety Map
![Illustrative safety map](screenshots/safety_map.png)

## Installation and Setup

Clone this repository using the URL from its GitHub Code menu, then open the project directory.

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and configure your own credentials. Never commit the populated `.env` file.

Start the backend in one terminal:

```bash
python tracking_server.py
```

Start the frontend in another terminal:

```bash
streamlit run app.py
```

For remote tracking, configure an HTTPS-accessible tracking server and the corresponding public URL. WhatsApp delivery requires valid API credentials and eligible recipients. Browser location permissions must be enabled.

## Security and Privacy

- Keep credentials in local environment configuration, outside version control.
- Do not publish personal contact databases, GPS records or session links.
- Tracking sessions are designed to expire and location sharing can be stopped.

## Limitations

- This is an academic prototype, not a certified emergency response service. In an emergency in India, call 112.
- GPS accuracy and continuous updates depend on browser permissions, connectivity and device capabilities.
- WhatsApp delivery is dependent on API configuration and service availability.
- Route suggestions use sample data and illustrative paths, not verified crime forecasts or turn-by-turn navigation. They do not guarantee safety.

## Future Enhancements

- Machine learning-based risk assessment using validated datasets.
- Voice-activated SOS and dedicated mobile application.
- Multi-user authentication and improved privacy controls.
- Potential integration with authorized emergency response services.

## Author

**Atharva Santosh Patil**  
B.Sc. Data Science (Honours)  
Savitribai Phule Pune University
