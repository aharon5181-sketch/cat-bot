import requests
import os
import re

WEBHOOK_URL = os.environ['WEBHOOK_URL']

def run_bot():
    api_url = "https://black-cat.thechats.click/api/messages"
    
    # 1. קבלת ה-ID האחרון מהטבלה
    try:
        last_id_response = requests.get(WEBHOOK_URL) # ה-GET יחזיר את ה-ID האחרון
        last_id = int(last_id_response.text)
    except:
        last_id = 0

    # 2. משיכת הודעות מהאתר
    try:
        response = requests.get(api_url, timeout=15)
        if response.status_code == 200:
            messages = response.json()
            messages.reverse() # מהישן לחדש
            
            for msg in messages:
                if msg['id'] > last_id:
                    text = msg.get('text', '')
                    
                    # חילוץ לינק לסרטון
                    video_url = ""
                    if "video-embedded#" in text:
                        match = re.search(r'https://cdn\.thechats\.click/[^\s\)]+', text)
                        if match:
                            video_url = match.group(0)
                    
                    # שליחה לשיטס
                    requests.post(WEBHOOK_URL, json={
                        "text": text, 
                        "video_url": video_url, 
                        "id": msg['id']
                    })
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    run_bot()
