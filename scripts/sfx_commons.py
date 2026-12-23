"""Tim tieng dong that cho tung canh tren Wikimedia Commons (chi lay CC0 / Public domain, khong can ghi nguon).

Dung: python sfx_commons.py JOB_DIR SFX_DIR
- Moi canh co the co "sfx_query" (tieng Anh, vd "rooster crowing"); neu khong co, tu suy tu prompt theo bang tu khoa.
- Tai file ve SFX_DIR/q_<slug>.mp3 (cat 12 giay, chuan hoa), ghi lai "sfx": "q_<slug>" vao JOB_DIR/script.json
  cho canh chua co tieng dong. Loi mang thi bo qua, video van dung binh thuong.
"""
import json, os, re, subprocess, sys, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "KyUcQueNha-video-bot/1.0 (personal channel tooling)"}
FREE = ("cc0", "public domain", "pd")
# tu khoa trong prompt -> cum tim kiem am thanh
MAP = [
    (("charcoal", "embers", "brazier", "fire", "flames", "hearth", "stove"), "fire crackling"),
    (("rain",), "rain"),
    (("wind", "gust", "breeze"), "wind"),
    (("rooster", "chicken", "dawn"), "rooster crowing"),
    (("market", "bargaining", "crowd", "queue"), "crowd market ambience"),
    (("bicycle bell",), "bicycle bell"),
    (("bicycle", "pedal"), "bicycle"),
    (("schoolyard", "children running", "playing", "skipping"), "children playing"),
    (("classroom", "writing"), "pencil writing paper"),
    (("water", "pond", "well", "basin", "river"), "water splash"),
    (("steam", "boil", "pot", "rice cooking"), "boiling water"),
    (("birds", "tree", "bamboo", "village lane"), "birds singing"),
    (("night", "crickets"), "crickets night"),
    (("bell", "church", "cathedral"), "church bell"),
    (("buffalo", "cow"), "cow moo"),
    (("dog",), "dog barking"),
    (("footsteps", "walking", "walks"), "footsteps gravel"),
    (("television", "tv"), "radio static"),
]


def get(params):
    q = API + "?" + urllib.parse.urlencode({**params, "format": "json"})
    with urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=40) as r:
        return json.load(r)


def find(query):
    d = get({"action": "query", "generator": "search", "gsrsearch": f"filetype:audio {query}", "gsrnamespace": 6,
             "gsrlimit": 15, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiextmetadatafilter": "LicenseShortName|Duration"})
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        lic = ii.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "").lower()
        if any(f in lic for f in FREE) and ii.get("url") and ii.get("size", 0) < 30_000_000:
            return ii["url"], p.get("title"), lic
    return None


def main():
    job, sfx_dir = sys.argv[1], sys.argv[2]
    os.makedirs(sfx_dir, exist_ok=True)
    path = os.path.join(job, "script.json")
    sc = json.load(open(path, encoding="utf-8"))
    got, log = {}, []
    for i, c in enumerate(sc["clips"]):
        if c.get("sfx") and not c.get("sfx_query"):
            continue
        q = c.get("sfx_query")
        if not q:
            low = c["prompt"].lower()
            q = next((v for keys, v in MAP if any(k in low for k in keys)), None)
        if not q:
            continue
        slug = "q_" + re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")
        out = os.path.join(sfx_dir, slug + ".mp3")
        if slug not in got:
            try:
                hit = find(q)
                if not hit:
                    log.append(f"{q}: khong co ban CC0"); got[slug] = False; continue
                url, title, lic = hit
                raw = out + ".src"
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                    open(raw, "wb").write(r.read())
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-t", "12", "-ac", "2", "-ar", "48000",
                                "-af", "loudnorm=I=-20:TP=-2,afade=t=in:d=0.2", out], check=True)
                os.remove(raw)
                got[slug] = True
                log.append(f"{q}: {title} ({lic})")
            except Exception as e:
                log.append(f"{q}: loi {e}"); got[slug] = False; continue
        if got.get(slug):
            c["sfx"] = slug
    json.dump(sc, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(log))


if __name__ == "__main__":
    main()
