import streamlit as st
import sqlite3
from pathlib import Path
import re
import os
from concurrent.futures import ThreadPoolExecutor

DB = Path(__file__).with_name('emergency_contacts.db')

def render():
    st.header('🚨 Emergency SOS')
    st.caption('Single-user academic prototype. Use only on your own device. In an emergency call 112; do not rely solely on this app.')
    with sqlite3.connect(DB) as db:
        db.execute('CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY, name TEXT, contacts TEXT)')
        row = db.execute('SELECT name, contacts FROM profile WHERE id=1').fetchone()
    import json
    name, contacts = (row[0], json.loads(row[1])) if row else ('', [])
    with st.expander('Manage trusted contacts', expanded=not contacts):
        with st.form('sos_contacts'):
            new_name = st.text_input('Your name', name)
            numbers = [st.text_input(f'WhatsApp contact {i+1} (with country code)', contacts[i] if i<len(contacts) else '', key=f'sos_phone_{i}') for i in range(5)]
            consent = st.checkbox('These contacts have agreed to receive emergency alerts')
            if st.form_submit_button('Save contacts'):
                clean = [n.strip().replace(' ', '') for n in numbers if n.strip()]
                if not new_name.strip() or not clean or not consent or any(not re.fullmatch(r'\+[1-9]\d{7,14}', n) for n in clean) or len(set(clean)) != len(clean):
                    st.error('Enter your name, unique international phone numbers and confirm consent.')
                else:
                    with sqlite3.connect(DB) as db:
                        db.execute('INSERT OR REPLACE INTO profile VALUES (1, ?, ?)', (new_name.strip(), json.dumps(clean)))
                    st.rerun()
    if not contacts:
        return
    st.write(f'{len(contacts)} trusted contacts saved.')
    try:
        from streamlit_js_eval import get_geolocation
        loc = get_geolocation()
    except Exception:
        loc = None
    coords = loc.get('coords', {}) if isinstance(loc, dict) else {}
    lat, lon = coords.get('latitude'), coords.get('longitude')
    valid = isinstance(lat, (int,float)) and isinstance(lon,(int,float)) and -90<=lat<=90 and -180<=lon<=180
    st.write('Location captured (last browser reading).' if valid else 'Location unavailable. Allow browser location access; alerts can still be sent without coordinates.')
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).with_name('.env'))
    configured = all(os.getenv(k) for k in ('TWILIO_ACCOUNT_SID','TWILIO_AUTH_TOKEN','TWILIO_WHATSAPP_FROM'))
    test = st.checkbox('Demo mode — no messages sent', value=True)
    if not configured and not test:
        st.warning('Configure WhatsApp credentials in .env first.')
    if st.button('🚨 SEND SOS', type='primary', disabled=not(test or configured), key='send_sos'):
        from datetime import datetime, timezone
        link = f'https://maps.google.com/?q={lat},{lon}' if valid else 'Location unavailable; please call me.'
        msg = f'EMERGENCY SOS: {name} needs immediate help. Please contact them. Alert time: {datetime.now(timezone.utc).isoformat(timespec="seconds")}. Last captured location: {link}'
        if test:
            st.info('Demo only. No WhatsApp messages were sent.')
            st.code(msg)
        else:
            from whatsapp_alert import send_alert
            with st.spinner('Submitting emergency alerts...'):
                with ThreadPoolExecutor(max_workers=5) as pool:
                    results = list(pool.map(lambda n: send_alert(n,msg), contacts))
            for n,(ok,status) in zip(contacts,results):
                (st.success if ok else st.error)(f'{n}: {status}')
