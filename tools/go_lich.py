"""Go lich hen: moi dong lenh/go-lich.txt la 1 video_id -> dat rieng tu, bo publishAt (khong xoa)."""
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
for vid in [l.strip() for l in open("lenh/go-lich.txt") if l.strip() and not l.startswith("#")]:
    try:
        st = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
        new = {k: st[k] for k in ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in st}
        new["privacyStatus"] = "private"; new["publishAt"] = None
        yt.videos().update(part="status", body={"id": vid, "status": new}).execute()
        import time; time.sleep(20)
        st2 = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
        print(vid, "ok", st2["privacyStatus"], st2.get("publishAt"))
    except Exception as e:
        print(vid, "loi", str(e)[:200])
