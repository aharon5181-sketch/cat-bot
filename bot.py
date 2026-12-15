import requests
import os
import dropbox
import json

def run_bot():
    url = os.environ.get('WEBHOOK_URL')
    print(f"DEBUG: Using Webhook URL: {url}") # זה ידפיס את הלינק ב-Logs של גיטהאב
    if not url:
        print("ERROR: WEBHOOK_URL is missing!")
        return
    raw_token = os.environ['DROPBOX_TOKEN']
    clean_token = "".join([c for c in raw_token if ord(c) < 128])
    dbx = dropbox.Dropbox(clean_token)
    
    print("Fetching messages from site...")
    response = requests.get("https://black-cat.thechats.click/api/messages")
    messages = response.json()
    print(f"Found {len(messages)} messages.")
    
    messages.reverse()
    
    for msg in messages:
        text = msg.get('text', '')
        if "video-embedded#" in text:
            print(f"Found video in message ID: {msg['id']}")
            video_url = text.split('(')[1].split(')')[0]
            filename = f"/video_{msg['id']}.mp4"
            
            print(f"Uploading {filename} to Dropbox...")
            video_content = requests.get(video_url).content
            dbx.files_upload(video_content, filename, mode=dropbox.files.WriteMode.overwrite)
            
                        # העלאה לדרופבוקס
            dbx.files_upload(video_content, filename, mode=dropbox.files.WriteMode.overwrite)
            
            # התיקון: ניסיון ליצור לינק, ואם הוא קיים - שליפת הלינק הקיים
            try:
                shared_link = dbx.sharing_create_shared_link(filename).url
            except:
                links = dbx.sharing_list_shared_links(path=filename).links
                shared_link = links[0].url
            
            direct_link = shared_link.replace("dl=0", "dl=1")

            
            print(f"Sending to Sheets: {direct_link}")
            res = requests.post(os.environ['WEBHOOK_URL'], json={
                "text": text, 
                "video_link": direct_link,
                "id": msg['id']
            })
            print(f"Sheets response: {res.status_code}")
        else:
            # נדפיס רק את ה-ID כדי לדעת שהוא עובר על ההודעות
            pass 

if __name__ == "__main__":
    run_bot()
