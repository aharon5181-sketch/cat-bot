import requests
import os
import dropbox
import json

def run_bot():
    print("Starting bot...")
    
    # בדיקת טוקן
    raw_token = os.environ.get('DROPBOX_TOKEN', '')
    if not raw_token:
        print("ERROR: DROPBOX_TOKEN is missing!")
        return
    clean_token = "".join([c for c in raw_token if ord(c) < 128])
    dbx = dropbox.Dropbox(clean_token)
    print("Dropbox connected.")
    
    # בדיקת אתר
    print("Fetching messages...")
    response = requests.get("https://black-cat.thechats.click/api/messages")
    print(f"Site response: {response.status_code}")
    
    messages = response.json()
    print(f"Found {len(messages)} messages.")
    messages.reverse()
    
    for msg in messages:
        text = msg.get('text', '')
        if "video-embedded#" in text:
            print(f"Found video in ID: {msg['id']}")
            video_url = text.split('(')[1].split(')')[0]
            filename = f"/video_{msg['id']}.mp4"
            
            print(f"Uploading {filename}...")
            video_content = requests.get(video_url).content
            dbx.files_upload(video_content, filename, mode=dropbox.files.WriteMode.overwrite)
            
            try:
                shared_link = dbx.sharing_create_shared_link(filename).url
            except:
                links = dbx.sharing_list_shared_links(path=filename).links
                shared_link = links[0].url
            
            direct_link = shared_link.replace("dl=0", "dl=0")
            if "dl=1" in direct_link:
                direct_link = direct_link.replace("dl=1", "dl=0")
            
            print(f"Sending to Sheets: {direct_link}")
            res = requests.post(os.environ['WEBHOOK_URL'], json={
                "text": text, 
                "video_link": direct_link,
                "id": msg['id']
            })
            print(f"Sheets response: {res.status_code}")

if __name__ == "__main__":
    run_bot()
