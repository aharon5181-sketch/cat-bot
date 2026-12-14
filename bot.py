import requests
import os

WEBHOOK_URL = os.environ['WEBHOOK_URL']

def run_bot():
    # ננסה לפנות לכתובת ה-API של האתר
    # בדרך כלל זה נראה ככה:
    api_url = "https://black-cat.thechats.click/api/messages" 
    
    try:
        response = requests.get(api_url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            # נשלח את התוכן לשיטס
            requests.post(WEBHOOK_URL, json={"message": str(data)})
        else:
            # אם זה נכשל, נשלח את הסטטוס כדי שנבין מה קורה
            requests.post(WEBHOOK_URL, json={"message": f"API Error: {response.status_code}"})
    except Exception as e:
        requests.post(WEBHOOK_URL, json={"message": f"Error: {str(e)}"})

if __name__ == "__main__":
    run_bot()
