"""Do kenh khac bang so lieu cong khai YouTube Data API (chi doc). Ghi bao-cao/kenh-khac.json.

Han muc: moi truy van tim kiem ton 1/100 luot search.list moi ngay; phan con lai khoang 3-4 don vi moi kenh.
"""
import csv, json, os, re, statistics, sys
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
                "mo_ta": s.get("description", "")[:160]}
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
for k in lenh.get("kenh_theo_doi", []):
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

# Binh luan noi bat (khong luu ten nguoi viet): video cung the loai va video manh nhat cua kenh theo doi.
theo_doi = set(lenh.get("kenh_theo_doi", []))
bl_ds = [max(k["video"], key=lambda x: x["view"]) for k in kq["kenh"] if k["id"] in theo_doi and k["video"]]
bl_ds += [x for x in kq["video_tim"] if "cung" in x["nhom"]]
kq["binh_luan"] = {}
for v in bl_ds[:lenh.get("so_binh_luan", 25)]:
    try:
        r = yt.commentThreads().list(part="snippet", videoId=v["id"], order="relevance", maxResults=10, textFormat="plainText").execute()
        kq["binh_luan"][v["id"]] = [v["ten_kenh"], v["tieu_de"]] + [
            [t["snippet"]["topLevelComment"]["snippet"]["textDisplay"][:200], t["snippet"]["topLevelComment"]["snippet"]["likeCount"]] for t in r["items"]]
    except HttpError as e:
        kq["loi"].append(["bl " + v["id"], loi(e)])

# So theo doi: moi lan chay them mot dong moi kenh, de biet kenh nao dang tang nhanh.
so = "bao-cao/kenh-theo-doi.csv"
moi_tao = not os.path.exists(so)
truoc = {}
if not moi_tao:
    for r in csv.DictReader(open(so, encoding="utf-8")):
        truoc[r["id"]] = r
with open(so, "a", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    if moi_tao:
        w.writerow(["luc", "id", "ten", "sub", "tong_view", "so_video"])
    for k in kq["kenh"]:
        if k["id"] in theo_doi:
            w.writerow([now.isoformat(timespec="minutes"), k["id"], k["ten"], k["sub"], k["tong_view"], k["so_video"]])

# Ban tom tat de doc nhanh.
with open("bao-cao/kenh-khac.md", "w", encoding="utf-8") as f:
    f.write(f"# So lieu kenh khac ({now:%d/%m/%Y %H:%M} UTC, {lenh['ngay']} ngay)\n\n## Kenh theo doi\n")
    f.write("| Kenh | Sub | View tang tu lan truoc | Video 30 ngay | Trung vi view | Video manh nhat 30 ngay |\n|---|---|---|---|---|---|\n")
    for k in sorted((k for k in kq["kenh"] if k["id"] in theo_doi), key=lambda k: -k["trung_vi_30n"]):
        m = max((x for x in k["video"] if x["dang"] >= tu), key=lambda x: x["view"], default=None)
        t = truoc.get(k["id"])
        tang = f"{k['tong_view'] - int(t['tong_view']):+,}" if t else "-"
        tot = f"{m['view']:,} / {m['giay']}s / {m['tieu_de'][:70]}" if m else "-"
        f.write("| " + " | ".join(str(x).replace("|", "/") for x in (k["ten"], f"{k['sub']:,}", tang, k["video_30n"], f"{int(k['trung_vi_30n']):,}", tot)) + " |\n")
    for nhom, ten in (("cung", "Cung the loai"), ("ngoai", "Khac the loai")):
        f.write(f"\n## {ten}: video nhieu view moi ngay nhat\n")
        ds = [v for v in kq["video_tim"] if nhom in v["nhom"]]
        ds.sort(key=lambda v: -v["view"] / max(1, (now - datetime.fromisoformat(v["dang"].replace("Z", "+00:00"))).days))
        for v in ds[:40]:
            f.write(f"- {v['view']:,} view, {v['giay']}s, {v['dang'][:10]}, {v['ten_kenh'][:30]}: {v['tieu_de'][:90]} (youtu.be/{v['id']})\n")

json.dump(kq, open("bao-cao/kenh-khac.json", "w", encoding="utf-8"), ensure_ascii=False, indent=None)
print("video", len(vs), "kenh", len(kq["kenh"]), "loi", len(kq["loi"]))
sys.exit(0 if vs else 1)
