"""Doi tieu de video da tai len: lenh/doi-tieu-de.json = {"video_id": "tieu de moi", ...}. Giu nguyen mo ta, tag, danh muc."""
import json, os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
info = json.loads(os.environ["YT_TOKEN_JSON"])
if not info.get("client_id"):
    cs = json.loads(os.environ["YT_CLIENT_SECRET_JSON"]); cs = cs.get("installed") or cs.get("web")
    info["client_id"], info["client_secret"] = cs["client_id"], cs["client_secret"]
c = Credentials.from_authorized_user_info(info); c.refresh(Request())
yt = build("youtube", "v3", credentials=c, cache_discovery=False)
for vid, title in json.load(open("lenh/doi-tieu-de.json", encoding="utf-8")).items():
    if vid.startswith("#"):
        continue
    try:
        sn = yt.videos().list(part="snippet", id=vid).execute()["items"][0]["snippet"]
        body = {k: sn[k] for k in ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage") if k in sn}
        body["title"] = title[:100]
        yt.videos().update(part="snippet", body={"id": vid, "snippet": body}).execute()
        print(vid, "ok", title)
    except Exception as e:
        print(vid, "loi", str(e)[:200])
