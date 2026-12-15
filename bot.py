import requests
import os
import dropbox
import re

def run_bot():
    # 1. חיבור לדרופבוקס עם ניקוי תווים לא תקינים
    raw_token = os.environ.get('DROPBOX_TOKEN', '')
    clean_token = "".join([c for c in raw_token if ord(c) < 128])
    dbx = dropbox.Dropbox(clean_token)
    
    # 2. משיכת הודעות מהאתר
    response = requests.get("https://black-cat.thechats.click/api/messages")
    messages = response.json()
    messages.reverse() # מהישן לחדש
    
    for msg in messages:
        text = msg.get('text', '')
        
        # אם יש סרטון
        if "video-embedded#" in text:
            video_url = text.split('(')[1].split(')')[0]
            filename = f"/video_{msg['id']}.mp4"
            
            # העלאה לדרופבוקס
            print(f"Uploading {filename}...")
            video_content = requests.get(video_url).content
            dbx.files_upload(video_content, filename, mode=dropbox.files.WriteMode.overwrite)
            
            # יצירת לינק לצפייה
            try:
                shared_link = dbx.sharing_create_shared_link(filename).url
            except:
                links = dbx.sharing_list_shared_links(path=filename).links
                shared_link = links[0].url
            
            # הפיכה ללינק צפייה (dl=0)
            direct_link = shared_link.replace("dl=1", "dl=0")
            
            # 3. שליחה ל-Google Sheets (פורמט data)
            payload = {
                "text": text, 
                "video_link": direct_link,
                "id": str(msg['id'])
            }
            
            print(f"Sending to Sheets: {direct_link}")
            res = requests.post(os.environ['WEBHOOK_URL'], data=payload)
            print(f"Sheets response: {res.status_code}")

if __name__ == "__main__":
    run_bot()
