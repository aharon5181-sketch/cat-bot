import requests
from bs4 import BeautifulSoup
import os

WEBHOOK_URL = os.environ['WEBHOOK_URL']
URL = "https://black-cat.thechats.click/"

def run_bot():
    try:
        # שליחת בקשה לאתר
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(URL, headers=headers, timeout=15)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # ננסה לשלוף את כל הטקסט שנמצא בתוך תגיות div או p
            # זה ייתן לנו אינדיקציה אם אנחנו מצליחים לקרוא משהו
            text_content = [tag.get_text(strip=True) for tag in soup.find_all(['div', 'p']) if len(tag.get_text(strip=True)) > 10]
            
            # נשלח את 3 ההודעות הראשונות שמצאנו ל-Google Sheet
            for msg in text_content[:3]:
                requests.post(WEBHOOK_URL, json={"message": msg})
        else:
            requests.post(WEBHOOK_URL, json={"message": f"שגיאת חיבור: {response.status_code}"})
            
    except Exception as e:
        requests.post(WEBHOOK_URL, json={"message": f"שגיאה בקוד: {str(e)}"})

if __name__ == "__main__":
    run_bot()
