import requests
import os
import dropbox
import re

def run_bot():
    raw_token = os.environ['DROPBOX_TOKEN']
    clean_token = "".join([c for c in raw_token if ord(c) < 128])
    dbx = dropbox.Dropbox(clean_token)
    
    response = requests.get("https://black-cat.thechats.click/api/messages")
    messages = response.json()
    messages.reverse()
    
    for msg in messages:
        text = msg.get('text', '')
        
        # ניקוי הטקסט: מוחק את הלינק של האתר מהתיאור
        clean_text = re.sub(r'\[.*?\]\(.*?\)', '', text).strip()
        
        if "video-embedded#" in text:
            video_url = text.split('(')[1].split(')')[0]
            filename = f"/video_{msg['id']}.mp4"
            
            # העלאה לדרופבוקס
            video_content = requests.get(video_url).content
            dbx.files_upload(video_content, filename, mode=dropbox.files.WriteMode.overwrite)
            
            # יצירת לינק לצפייה
            try:
                shared_link = dbx.sharing_create_shared_link(filename).url
            except:
                links = dbx.sharing_list_shared_links(path=filename).links
                shared_link = links[0].url
            
            direct_link = shared_link.replace("dl=0", "dl=0")
            if "dl=1" in direct_link:
                direct_link = direct_link.replace("dl=1", "dl=0")
            
            # שליחה ל-Google Sheets עם הטקסט הנקי
            requests.post(os.environ['WEBHOOK_URL'], json={
                "text": clean_text, 
                "video_link": direct_link,
                "id": msg['id']
            })

if __name__ == "__main__":
    run_bot()
