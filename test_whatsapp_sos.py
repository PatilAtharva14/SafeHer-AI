from meta_whatsapp import send_alert

number = input("Enter WhatsApp number with country code: ").strip()

message = (
    "SAFEHER AI - TEST ALERT\n\n"
    "This is a test of the emergency notification system.\n"
    "There is no actual emergency.\n\n"
    "SafeHer AI - Women Safety System"
)

success, response = send_alert(number, message)

print("\n--- WhatsApp API Result ---")

if success:
    print("SUCCESS:", response)
else:
    print("FAILED:", response)