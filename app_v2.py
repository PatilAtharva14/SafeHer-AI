
import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from ui import apply_theme, render_header, render_overview

st.set_page_config(
    page_title="SafeHer AI",
    page_icon="🛡️",
    layout="wide"
)

# Apply professional UI
apply_theme()
render_header()
render_overview()

# Emergency SOS module
try:
    from sos import render
    render()

except Exception as e:
    st.error("SOS service is temporarily unavailable.")
    st.exception(e)

st.divider()

st.subheader("🗺️ Safe Route Planner")
st.caption(
    "Demonstration using sample crime data. "
    "Routes are illustrative and do not guarantee safety."
)


# --- Expanded Crime Data (with more locations) ---
data = {
    'area': ['Shivaji Nagar', 'Kothrud', 'Koregaon Park', 'Swargate', 'Baner', 'Wakad',
             'Hadapsar', 'Pimple Saudagar', 'Viman Nagar', 'Aundh', 'Pune Station', 'Kharadi'],
    'latitude': [18.5204, 18.5074, 18.5362, 18.5010, 18.5590, 18.5984,
                 18.5015, 18.5971, 18.5670, 18.5578, 18.5200, 18.5625],
    'longitude': [73.8567, 73.8074, 73.8670, 73.8720, 73.7862, 73.7633,
                  73.9230, 73.8012, 73.9123, 73.8111, 73.8550, 73.9167],
    'crime_morning': [3, 2, 1, 3, 2, 1, 2, 1, 2, 3, 2, 1],
    'crime_afternoon': [4, 3, 2, 4, 3, 2, 3, 2, 3, 4, 3, 2],
    'crime_night': [6, 5, 3, 6, 5, 3, 5, 3, 4, 5, 4, 3]
}
crime_df = pd.DataFrame(data)

# --- Sidebar Emergency Contacts ---
st.sidebar.header("📞 Emergency Contacts")
emergency_numbers = {
    "Police": "100",
    "Women Helpline": "1091",
    "Ambulance": "108"
}
for key, val in emergency_numbers.items():
    st.sidebar.info(f"{key}: {val}")

# --- User Inputs ---
start_area = st.selectbox("Select Starting Area", crime_df['area'])
end_area = st.selectbox("Select Destination Area", crime_df['area'])
travel_time = st.time_input("Select Time of Travel (12-hour clock)")

# Determine time of day
hour = travel_time.hour
if 6 <= hour < 12:
    period = 'morning'
elif 12 <= hour < 18:
    period = 'afternoon'
else:
    period = 'night'

# --- Initialize Map ---
m = folium.Map(
    location=[18.5204, 73.8567],
    zoom_start=12,
    tiles="OpenStreetMap",
    control_scale=True
)
# Add crime points
for idx, row in crime_df.iterrows():
    crime_count = row[f'crime_{period}']
    folium.CircleMarker(
        location=[row['latitude'], row['longitude']],
        radius=8,
        color='red' if crime_count > 4 else 'orange',
        fill=True,
        fill_opacity=0.6,
        popup=f"{row['area']} - Crime Count ({period}): {crime_count}"
    ).add_to(m)

# --- Route Recommendation ---
start_data = crime_df[crime_df['area'] == start_area].iloc[0]
end_data = crime_df[crime_df['area'] == end_area].iloc[0]

start_crime = start_data[f'crime_{period}']
end_crime = end_data[f'crime_{period}']
avg_crime = (start_crime + end_crime) / 2

# Safety color
if avg_crime <= 2:
    route_color = 'green'
    safety_status = "Safe ✅"
elif avg_crime <= 4:
    route_color = 'orange'
    safety_status = "Moderate ⚠️"
else:
    route_color = 'red'
    safety_status = "Unsafe ❌"

# Start & End markers
folium.Marker(
    [start_data['latitude'], start_data['longitude']],
    popup=f"Start: {start_area}",
    icon=folium.Icon(color='green')
).add_to(m)
folium.Marker(
    [end_data['latitude'], end_data['longitude']],
    popup=f"End: {end_area}",
    icon=folium.Icon(color='red')
).add_to(m)

# Route line
folium.PolyLine(
    locations=[[start_data['latitude'], start_data['longitude']],
               [end_data['latitude'], end_data['longitude']]],
    color=route_color,
    weight=4,
    opacity=0.7
).add_to(m)

# --- Alternative Route Suggestion ---
alt_route_text = "✅ Route is Safe — No alternative needed."

# Show alternate route only if current route is moderate or unsafe
if avg_crime > 2:
    # Find safer areas (crime rate lower than average)
    safe_areas = crime_df[
    crime_df[f'crime_{period}'] < avg_crime
    ].copy()

    if not safe_areas.empty:
        # Approximate middle of main route
        mid_lat = (start_data['latitude'] + end_data['latitude']) / 2
        mid_lon = (start_data['longitude'] + end_data['longitude']) / 2

        # Find nearest safer area to midpoint
        safe_areas['distance'] = ((safe_areas['latitude'] - mid_lat) ** 2 +
                                  (safe_areas['longitude'] - mid_lon) ** 2)
        alt_area = safe_areas.sort_values('distance').iloc[0]

        # Add blue marker for alternate area
        folium.Marker(
            [alt_area['latitude'], alt_area['longitude']],
            popup=f"Alternate Safe Stop: {alt_area['area']} (Crime: {alt_area[f'crime_{period}']})",
            icon=folium.Icon(color='blue', icon='info-sign')
        ).add_to(m)

        # Draw green dashed line for alternate route
        folium.PolyLine(
            locations=[
                [start_data['latitude'], start_data['longitude']],
                [alt_area['latitude'], alt_area['longitude']],
                [end_data['latitude'], end_data['longitude']]
            ],
            color='green',
            weight=3,
            dash_array='10',
            opacity=0.7,
            tooltip=f"Alternate Safer Route via {alt_area['area']}"
        ).add_to(m)

        alt_route_text = f"💡 Alternate safer route suggested via **{alt_area['area']}** (Crime Count: {alt_area[f'crime_{period}']})"
    else:
        alt_route_text = "⚠️ No nearby safer route found."

# Add info to route summary
st.markdown(f"**Alternate Route Info:** {alt_route_text}")


# --- Route Summary ---
st.subheader("📝 Route Summary")
st.markdown(f"""
- **Start Area:** {start_area} — Crime Count ({period}): {start_crime}
- **End Area:** {end_area} — Crime Count ({period}): {end_crime}
- **Time:** {travel_time.strftime('%I:%M %p')} ({period})
- **Average Crime:** {avg_crime:.1f}
- **Safety Status:** {safety_status}
""")

# --- Display Map ---
st.subheader("📍 Pune Safety Map")
st_folium(m, width=700, height=500)
