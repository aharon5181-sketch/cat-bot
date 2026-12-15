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
            
            print(f"Uploading {filename} to Dropbox...")
            video_content = requests.get(video_url).content
            dbx.files_upload(video_content, filename, mode=dropbox.files.WriteMode.overwrite)
            
            shared_link = dbx.sharing_create_shared_link(filename).url
            direct_link = shared_link.replace("dl=0", "dl=1")
            
            print(f"Sending to Sheets: {direct_link}")
            # שליחה ל-Google Sheets
            res = requests.post(os.environ['WEBHOOK_URL'], json={
                "text": text, 
                "video_link": direct_link,
                "id": msg['id']
            })
            print(f"Sheets response: {res.status_code}")
