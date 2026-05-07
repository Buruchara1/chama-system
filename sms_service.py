import africastalking

USERNAME = "sandbox"
API_KEY = "YOUR_API_KEY"

africastalking.initialize(USERNAME, API_KEY)

sms = africastalking.SMS


def send_sms(phone, message):
    try:
        response = sms.send(message, [phone])
        return response
    except Exception as e:
        print("SMS ERROR:", e)
        return None