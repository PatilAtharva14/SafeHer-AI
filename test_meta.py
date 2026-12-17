
from meta_whatsapp import send_alert

number = input(
    "Enter verified WhatsApp number with country code: "
).strip()

message = (
    "🚨 WOMEN SAFETY SOS - TEST ALERT 🚨\n\n"
    "This is a test of the emergency alert system.\n"
    "No actual emergency has occurred.\n\n"
    "Sample Location:\n"
    "https://maps.google.com/?q=18.5204,73.8567"
)

success, status = send_alert(number, message)

if success:
    print("SUCCESS:", status)
else:
    print("FAILED:", status)
