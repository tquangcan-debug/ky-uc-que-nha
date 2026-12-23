"""Xem ket qua tim am thanh tren Wikimedia Commons va giay phep."""
import sys
sys.path.insert(0, "scripts")
import sfx_commons as S
for q in ["fire crackling", "fire", "rooster", "rain", "wind", "crickets", "birds", "market", "children playing", "bicycle bell", "footsteps", "water"]:
    try:
        d = S.get({"action": "query", "generator": "search", "gsrsearch": f"filetype:audio {q}", "gsrnamespace": 6, "gsrlimit": 10,
                   "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiextmetadatafilter": "LicenseShortName"})
        ps = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
        print(q, "->", [(p["title"][5:45], (p.get("imageinfo") or [{}])[0].get("extmetadata", {}).get("LicenseShortName", {}).get("value")) for p in ps])
    except Exception as e:
        print(q, "loi", e)
