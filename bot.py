import requests
import os
import dropbox

def run_bot():
    # הנה הניקוי של ה-Token עם הרווחים הנכונים:
    raw_token = os.environ['DROPBOX_TOKEN']
    clean_token = "".join([c for c in raw_token if ord(c) < 128])
    dbx = dropbox.Dropbox(clean_token)
    
    response = requests.get("https://black-cat.thechats.click/api/messages")
    messages = response.json()
    
    for msg in messages:
        text = msg.get('text', '')
        if "video-embedded#" in text:
            video_url = text.split('(')[1].split(')')[0]
            video_content = requests.get(video_url).content
            
            # העלאה לדרופבוקס
            dbx.files_upload(video_content, f"/video_{msg['id']}.mp4", mode=dropbox.files.WriteMode.overwrite)

if __name__ == "__main__":
    run_bot()
