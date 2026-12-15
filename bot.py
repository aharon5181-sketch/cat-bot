import requests
import os
import re
import dropbox

def clean_env(name):
    val = os.environ[name]
    return "".join(c for c in val if ord(c) < 128).strip()

def get_dropbox_client():
    return dropbox.Dropbox(
        oauth2_refresh_token=clean_env('DROPBOX_REFRESH_TOKEN'),
        app_key=clean_env('DROPBOX_APP_KEY'),
        app_secret=clean_env('DROPBOX_APP_SECRET')
    )

def get_existing_ids(webhook_url):
    try:
        res = requests.get(webhook_url, timeout=15)
        if res.status_code == 200:
            return set(str(x) for x in res.json())
    except Exception as e:
        print(f"Warning: could not fetch existing IDs: {e}")
    return set()

def upload_to_dropbox(dbx, media_url, filename):
    content = requests.get(media_url, timeout=30).content
    dbx.files_upload(content, filename, mode=dropbox.files.WriteMode.overwrite)
    try:
        shared_link = dbx.sharing_create_shared_link(filename).url
    except Exception:
        links = dbx.sharing_list_shared_links(path=filename).links
        shared_link = links[0].url

    if "dl=1" in shared_link:
        return shared_link.replace("dl=1", "dl=0")
    if "dl=0" not in shared_link:
        sep = "&" if "?" in shared_link else "?"
        return f"{shared_link}{sep}dl=0"
    return shared_link

def run_bot():
    webhook_url = clean_env('WEBHOOK_URL')
    dbx = get_dropbox_client()

    existing_ids = get_existing_ids(webhook_url)
    print(f"Loaded {len(existing_ids)} existing IDs from Sheets.")

    response = requests.get("https://black-cat.thechats.click/api/messages", timeout=15)
    messages = response.json()
    messages.reverse()  # מהישן לחדש

    for msg in messages:
        msg_id = str(msg.get('id', ''))
        if not msg_id or msg.get('deleted') or msg_id in existing_ids:
            continue

        raw_text = msg.get('text', '')
        clean_text = re.sub(r'\[[^\]]*\]\([^\)]*\)', '', raw_text).strip()

        media_link = ""
        media_type = ""

        match = re.search(r'\[(video|image)-embedded#\]\((https?://[^\s\)]+)\)', raw_text)
        if match:
            media_type = match.group(1)
            media_url = match.group(2)
            ext = "mp4" if media_type == "video" else "jpg"
            filename = f"/{media_type}_{msg_id}.{ext}"
            try:
                print(f"Uploading {filename}...")
                media_link = upload_to_dropbox(dbx, media_url, filename)
            except Exception as e:
                print(f"Error uploading {msg_id}: {e}")

        payload = {
            "text": clean_text if clean_text else "(ללא טקסט)",
            "media_link": media_link,
            "media_type": media_type,
            "id": msg_id
        }
        res = requests.post(webhook_url, json=payload, timeout=15)
        print(f"Sent ID {msg_id} -> Sheets: {res.status_code} ({res.text[:30]})")

if __name__ == "__main__":
    run_bot()
