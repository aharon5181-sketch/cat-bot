import requests
import os

WEBHOOK_URL = os.environ['WEBHOOK_URL']

def run_bot():
    # נשלח הודעת בדיקה פשוטה כדי לראות אם ה-Webhook עובד
    test_message = "בדיקת תקשורת: הבוט עובד!"
    try:
        response = requests.post(WEBHOOK_URL, json={"message": test_message})
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    run_bot()
