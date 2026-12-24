"""Bao cao kenh: so sub, tong view, view/thich/binh luan 20 video moi nhat, video dang hen gio. Ghi ra stdout."""
import json, os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
info = json.loads(os.environ["YT_TOKEN_JSON"])
if not info.get("client_id"):
    cs = json.loads(os.environ["YT_CLIENT_SECRET_JSON"]); cs = cs.get("installed") or cs.get("web")
    info["client_id"], info["client_secret"] = cs["client_id"], cs["client_secret"]
try:
    import urllib.request, urllib.parse
    body = urllib.parse.urlencode({"grant_type": "refresh_token", "refresh_token": info["refresh_token"],
                                   "client_id": info["client_id"], "client_secret": info["client_secret"]}).encode()
    r = json.loads(urllib.request.urlopen("https://oauth2.googleapis.com/token", body, timeout=30).read())
    print("refresh_token_expires_in", r.get("refresh_token_expires_in"))  # chi in so giay, khong in token
except Exception as e:
    print("refresh_token_expires_in loi", type(e).__name__)
c = Credentials.from_authorized_user_info(info)
c.refresh(Request())
print("token_ok", c.expiry)
yt = build("youtube", "v3", credentials=c, cache_discovery=False)
ch = yt.channels().list(part="statistics,contentDetails,snippet", mine=True).execute()["items"][0]
print("kenh", ch["snippet"]["title"], json.dumps(ch["statistics"]))
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids = [i["contentDetails"]["videoId"] for i in yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=30).execute()["items"]]
vs = yt.videos().list(part="snippet,statistics,status,contentDetails", id=",".join(ids)).execute()["items"]
for v in vs:
    s, st = v["statistics"], v["status"]
    print(json.dumps({"id": v["id"], "title": v["snippet"]["title"][:60], "published": v["snippet"]["publishedAt"],
                      "privacy": st["privacyStatus"], "publishAt": st.get("publishAt"),
                      "view": s.get("viewCount"), "like": s.get("likeCount"), "cmt": s.get("commentCount"), "dur": v["contentDetails"]["duration"], "tags": len(v["snippet"].get("tags", []))}, ensure_ascii=False))
# Kiem tra binh luan co bi tat khong
for v in [x for x in vs if x["status"]["privacyStatus"] == "public"][:4]:
    try:
        n = len(yt.commentThreads().list(part="id", videoId=v["id"], maxResults=5).execute().get("items", []))
        print("binh_luan", v["id"], "mo", n, "madeForKids", v["status"].get("madeForKids"))
    except Exception as e:
        print("binh_luan", v["id"], "loi", str(e)[:160])
