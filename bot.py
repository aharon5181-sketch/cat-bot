import requests
import os
import dropbox
import json

def run_bot():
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
            
            # העלאה לדרופבוקס
            video_content = requests.get(video_url).content
            dbx.files_upload(video_content, filename, mode=dropbox.files.WriteMode.overwrite)
            
            # יצירת לינק לצפייה
            try:
                shared_link = dbx.sharing_create_shared_link(filename).url
            except:
                links = dbx.sharing_list_shared_links(path=filename).links
                shared_link = links[0].url
            
            direct_link = shared_link.replace("dl=1", "dl=0")
            
            # שליחה ל-Google Sheets
            payload = {
                "text": text, 
                "video_link": direct_link,
                "id": str(msg['id'])
            }
            res = requests.post(os.environ['WEBHOOK_URL'], json=payload)
            print(f"Sheets response: {res.status_code}")

if __name__ == "__main__":
    run_bot()
