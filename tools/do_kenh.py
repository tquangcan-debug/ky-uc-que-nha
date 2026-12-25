"""Do kenh khac bang so lieu cong khai YouTube Data API (chi doc). Ghi bao-cao/kenh-khac.json.

Han muc: moi truy van tim kiem ton 1/100 luot search.list moi ngay; phan con lai khoang 3-4 don vi moi kenh.
"""
import json, os, re, statistics, sys
from datetime import datetime, timedelta, timezone
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

info = json.loads(os.environ["YT_TOKEN_JSON"])
if not info.get("client_id"):
    cs = json.loads(os.environ["YT_CLIENT_SECRET_JSON"])
    cs = cs.get("installed") or cs.get("web")
    info["client_id"], info["client_secret"] = cs["client_id"], cs["client_secret"]
cred = Credentials.from_authorized_user_info(info)
cred.refresh(Request())
yt = build("youtube", "v3", credentials=cred, cache_discovery=False)

lenh = json.load(open("lenh/do-kenh.json", encoding="utf-8"))
now = datetime.now(timezone.utc)
tu = (now - timedelta(days=lenh["ngay"])).strftime("%Y-%m-%dT%H:%M:%SZ")


def loi(e):
    return re.sub(r"https?://\S+", "", str(e))[:200]


def giay(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    a, b, c, e = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return a * 86400 + b * 3600 + c * 60 + e


def lo(ids, n=50):
    ids = list(ids)
    return [ids[i:i + n] for i in range(0, len(ids), n)]


def lay_video(ids):
    ra = {}
    for nhom in lo(ids):
        for v in yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(nhom)).execute()["items"]:
            s, st = v["snippet"], v["statistics"]
            ra[v["id"]] = {
                "id": v["id"], "kenh": s["channelId"], "ten_kenh": s["channelTitle"], "tieu_de": s["title"],
                "dang": s["publishedAt"], "giay": giay(v["contentDetails"].get("duration")),
                "view": int(st.get("viewCount", 0)), "thich": int(st.get("likeCount", 0)),
                "bl": int(st["commentCount"]) if "commentCount" in st else None,
                "mo_ta": s.get("description", "")[:300], "the": s.get("tags", [])[:12]}
    return ra


kq = {"luc": now.isoformat(), "loi": [], "tim": {}}
nguon = {}
for nhom, ds in (("cung", lenh["tim"]), ("ngoai", lenh["tim_ngoai"])):
    for q in ds:
        try:
            r = yt.search().list(part="id", q=q, type="video", order="viewCount", publishedAfter=tu, videoDuration="short",
                                 regionCode="VN", maxResults=50, **({} if q.isascii() else {"relevanceLanguage": "vi"})).execute()
            kq["tim"][q] = [i["id"]["videoId"] for i in r["items"]]
            for i in kq["tim"][q]:
                nguon.setdefault(i, set()).add(nhom)
        except HttpError as e:
            kq["loi"].append([q, loi(e)])
vs = lay_video(nguon)
for i, v in vs.items():
    v["nhom"] = sorted(nguon[i])
kq["video_tim"] = sorted(vs.values(), key=lambda v: -v["view"])

try:
    kq["thinh_hanh_vn"] = [
        {"tieu_de": v["snippet"]["title"], "kenh": v["snippet"]["channelTitle"], "view": int(v["statistics"].get("viewCount", 0)),
         "giay": giay(v["contentDetails"]["duration"])}
        for v in yt.videos().list(part="snippet,statistics,contentDetails", chart="mostPopular", regionCode="VN", maxResults=50).execute()["items"]]
except HttpError as e:
    kq["loi"].append(["thinh_hanh", loi(e)])

# Kenh cung the loai duoc uu tien 2/3 so cho.
chon = []
for nhom, n in (("cung", lenh["so_kenh"] * 2 // 3), ("ngoai", lenh["so_kenh"] // 3)):
    for v in kq["video_tim"]:
        if n and nhom in v["nhom"] and v["kenh"] not in chon:
            chon.append(v["kenh"])
            n -= 1
for k in lenh.get("kenh_them", []):
    if k not in chon:
        chon.append(k)

kq["kenh"] = []
for nhom in lo(chon):
    for c in yt.channels().list(part="snippet,statistics,contentDetails", id=",".join(nhom)).execute()["items"]:
        up = c["contentDetails"]["relatedPlaylists"]["uploads"]
        try:
            pl = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50).execute()["items"]
        except HttpError as e:
            kq["loi"].append([c["id"], loi(e)])
            continue
        v = sorted(lay_video([p["contentDetails"]["videoId"] for p in pl]).values(), key=lambda x: x["dang"], reverse=True)
        moi = [x for x in v if x["dang"] >= tu]
        kq["kenh"].append({
            "id": c["id"], "ten": c["snippet"]["title"], "handle": c["snippet"].get("customUrl"), "lap": c["snippet"]["publishedAt"][:10],
            "nuoc": c["snippet"].get("country"), "sub": int(c["statistics"].get("subscriberCount", 0)),
            "tong_view": int(c["statistics"].get("viewCount", 0)), "so_video": int(c["statistics"].get("videoCount", 0)),
            "gioi_thieu": c["snippet"].get("description", "")[:300],
            "video_30n": len(moi), "trung_vi_30n": statistics.median([x["view"] for x in moi]) if moi else 0,
            "tong_view_30n": sum(x["view"] for x in moi), "video": v})

# Binh luan noi bat (khong luu ten nguoi viet) cho video cung the loai nhieu view nhat.
kq["binh_luan"] = {}
for v in [x for x in kq["video_tim"] if "cung" in x["nhom"]][:lenh.get("so_binh_luan", 25)]:
    try:
        r = yt.commentThreads().list(part="snippet", videoId=v["id"], order="relevance", maxResults=10, textFormat="plainText").execute()
        kq["binh_luan"][v["id"]] = [[t["snippet"]["topLevelComment"]["snippet"]["textDisplay"][:200],
                                     t["snippet"]["topLevelComment"]["snippet"]["likeCount"]] for t in r["items"]]
    except HttpError as e:
        kq["loi"].append(["bl " + v["id"], loi(e)])

json.dump(kq, open("bao-cao/kenh-khac.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("video", len(vs), "kenh", len(kq["kenh"]), "loi", len(kq["loi"]))
sys.exit(0 if vs else 1)
