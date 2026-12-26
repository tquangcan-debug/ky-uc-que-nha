"""Soi ky cac video ghi trong lenh/soi-video.txt (moi dong mot id): mo ta day du, binh luan, khung hinh cong khai.
Kem so lieu Analytics cua kenh minh (neu API da bat). Ket qua: bao-cao/soi/. Chi doc."""
import io, json, os, re, urllib.request
from datetime import date
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from PIL import Image

info = json.loads(os.environ["YT_TOKEN_JSON"])
if not info.get("client_id"):
    cs = json.loads(os.environ["YT_CLIENT_SECRET_JSON"])
    cs = cs.get("installed") or cs.get("web")
    info["client_id"], info["client_secret"] = cs["client_id"], cs["client_secret"]
cred = Credentials.from_authorized_user_info(info)
cred.refresh(Request())
yt = build("youtube", "v3", credentials=cred, cache_discovery=False)
ids = open("lenh/soi-video.txt").read().split()
os.makedirs("bao-cao/soi", exist_ok=True)
ra = {"video": [], "analytics": {}}


def loi(e):
    return re.sub(r"https?://\S+", "", str(e))[:300]


for i in range(0, len(ids), 50):
    for v in yt.videos().list(part="snippet,statistics,contentDetails,status", id=",".join(ids[i:i + 50])).execute()["items"]:
        o = {"id": v["id"], "kenh": v["snippet"]["channelTitle"], "tieu_de": v["snippet"]["title"], "mo_ta": v["snippet"]["description"],
             "the": v["snippet"].get("tags"), "so": v["statistics"], "dai": v["contentDetails"]["duration"],
             "ai": v["status"].get("containsSyntheticMedia"), "bl": []}
        try:
            r = yt.commentThreads().list(part="snippet", videoId=v["id"], order="relevance", maxResults=30, textFormat="plainText").execute()
            o["bl"] = [[t["snippet"]["topLevelComment"]["snippet"]["likeCount"], t["snippet"]["topLevelComment"]["snippet"]["textDisplay"][:250]] for t in r["items"]]
        except HttpError as e:
            o["bl"] = loi(e)
        ra["video"].append(o)

try:
    an = build("youtubeAnalytics", "v2", credentials=cred, cache_discovery=False)
    ky = {"ids": "channel==MINE", "startDate": "2026-11-25", "endDate": date.today().isoformat()}
    cho = {
        "video": dict(dimensions="video", metrics="views,engagedViews,averageViewDuration,averageViewPercentage,likes,subscribersGained", sort="-views", maxResults=50),
        "nguon": dict(dimensions="insightTrafficSourceType", metrics="views,averageViewPercentage"),
        "ngay": dict(dimensions="day", metrics="views,engagedViews,subscribersGained"),
        "nuoc": dict(dimensions="country", metrics="views", sort="-views", maxResults=10),
        "tuoi": dict(dimensions="ageGroup,gender", metrics="viewerPercentage"),
    }
    for ten, q in cho.items():
        try:
            ra["analytics"][ten] = an.reports().query(**ky, **q).execute().get("rows", [])
        except HttpError as e:
            ra["analytics"][ten] = loi(e)
    for vid in ("XrhotnjMmzY", "pjj23EqbyQw", "eDDohwfKmdQ", "Zf-K8NfppIE", "hXcXstiyWtg"):
        try:
            ra["analytics"]["giu_" + vid] = an.reports().query(**ky, dimensions="elapsedVideoTimeRatio", metrics="audienceWatchRatio", filters="video==" + vid).execute().get("rows", [])
        except HttpError as e:
            ra["analytics"]["giu_" + vid] = loi(e)
except Exception as e:
    ra["analytics"]["loi"] = loi(e)
json.dump(ra, open("bao-cao/soi/soi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# Moi hang mot video: anh bia + 3 khung hinh YouTube tu chup o 1/4, 1/2, 3/4.
W, H = 270, 480
t = Image.new("RGB", (W * 4, H * len(ids)))
for y, i in enumerate(ids):
    for x, ten in enumerate((("oardefault", "hq720"), ("oar1", "hq1"), ("oar2", "hq2"), ("oar3", "hq3"))):
        for n in ten:
            try:
                a = Image.open(io.BytesIO(urllib.request.urlopen(f"https://i.ytimg.com/vi/{i}/{n}.jpg", timeout=20).read())).convert("RGB")
            except OSError:
                continue
            if a.width > a.height:  # khung ngang co vien den hai ben: cat lay phan doc o giua
                g = int(a.height * 9 / 16)
                a = a.crop(((a.width - g) // 2, 0, (a.width + g) // 2, a.height))
            t.paste(a.resize((W, H)), (W * x, H * y))
            break
for n in range(0, len(ids), 4):
    t.crop((0, H * n, W * 4, min(H * (n + 4), t.height))).save(f"bao-cao/soi/khung-{n // 4 + 1}.jpg", quality=82)
