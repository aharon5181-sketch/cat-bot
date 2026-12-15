import requests
import os
import dropbox
import json

def run_bot():
    # חיבור לדרופבוקס
    raw_token = os.environ['DROPBOX_TOKEN']
    clean_token = "".join([c for c in raw_token if ord(c) < 128])
    dbx = dropbox.Dropbox(clean_token)
    
    response = requests.get("https://black-cat.thechats.click/api/messages")
    messages = response.json()
    messages.reverse()
    
    for msg in messages:
        text = msg.get('text', '')
        if "video-embedded#" in text:
            video_url = text.split('(')[1].split(')')[0]
            filename = f"/video_{msg['id']}.mp4"
            
            # 1. העלאה לדרופבוקס
            video_content = requests.get(video_url).content
            dbx.files_upload(video_content, filename, mode=dropbox.files.WriteMode.overwrite)
            
            # 2. יצירת לינק שיתוף (ציבורי)
            shared_link_metadata = dbx.sharing_create_shared_link(filename)
            # הופכים את הלינק ללינק הורדה ישירה (משנים את ה-dl=0 ל-dl=1)
            direct_link = shared_link_metadata.url.replace("dl=0", "dl=1")
            
            # 3. שליחה ל-Google Sheets (דרך ה-Webhook הקיים שלך)
            requests.post(os.environ['WEBHOOK_URL'], json={
                "text": text, 
                "video_link": direct_link,
                "id": msg['id']
            })
