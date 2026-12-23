"""Lap thu vien tieng dong mien phi tu Wikimedia Commons (CC0, Public domain, CC BY - khong lay SA/NC).
Ghi file vao am-thanh/<nhom>.mp3 va am-thanh/NGUON.txt (ghi nguon cho ban CC BY)."""
import json, os, re, subprocess, time, urllib.parse, urllib.request
API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "KyUcQueNha-video-bot/1.0 (personal channel tooling)"}
NHOM = {
    "lua_chay": ["fire crackling", "campfire", "fireplace", "burning wood"],
    "mua": ["rain", "rainfall"],
    "gio": ["wind", "wind howling"],
    "ga_gay": ["rooster", "cock crow", "rooster crowing"],
    "de_kenh": ["crickets", "cricket chirping", "insects night"],
    "ve_sau": ["cicada", "cicadas"],
    "cho_bua": ["market", "street market", "market ambience"],
    "tre_choi": ["children playing", "playground"],
    "chuong_xe_dap": ["bicycle bell"],
    "xe_dap": ["bicycle", "bicycle riding"],
    "buoc_chan": ["footsteps", "walking"],
    "nuoc": ["water splash", "stream", "water pouring"],
    "nuoc_soi": ["boiling water", "boiling"],
    "chuong_nha_tho": ["church bell", "church bells"],
    "cho_sua": ["dog barking"],
    "trau_bo": ["cow", "cattle mooing"],
    "dan_hat_nha_tho": ["choir", "christmas carol"],
    "phao_tet": ["firecrackers", "firecracker"],
    "tieng_bep": ["cooking", "frying"],
    "but_viet": ["pencil writing", "writing on paper"],
    "la_cay": ["leaves rustling", "rustling leaves"],
    "song_que": ["river", "rowing boat"],
}
OK = lambda lic: lic and ("sa" not in lic.lower()) and ("nc" not in lic.lower()) and any(x in lic.lower() for x in ("cc0", "public domain", "cc by", "pd"))


def get(params):
    for k in range(5):
        try:
            q = API + "?" + urllib.parse.urlencode({**params, "format": "json"})
            with urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(20 * (k + 1)); continue
            raise
    print('het luot goi Commons', params.get('gsrsearch'), flush=True); return {}


os.makedirs("am-thanh", exist_ok=True)
credits = []
for nhom, qs in NHOM.items():
    out = f"am-thanh/{nhom}.mp3"
    if os.path.exists(out):
        continue
    done = False
    for q in qs:
        time.sleep(10)
        d = get({"action": "query", "generator": "search", "gsrsearch": f"filetype:audio {q}", "gsrnamespace": 6, "gsrlimit": 20,
                 "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiextmetadatafilter": "LicenseShortName|Artist|Duration"})
        ps = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
        for p in ps:
            ii = (p.get("imageinfo") or [{}])[0]
            md = ii.get("extmetadata", {})
            lic = md.get("LicenseShortName", {}).get("value", "")
            dur = float(re.sub(r"[^0-9.]", "", md.get("Duration", {}).get("value", "0") or "0") or 0)
            if not OK(lic) or not ii.get("url") or ii.get("size", 0) > 40_000_000 or (dur and dur < 4 and 'bell' not in q):
                continue
            try:
                time.sleep(3)
                raw = out + ".src"
                with urllib.request.urlopen(urllib.request.Request(ii["url"], headers=UA), timeout=120) as r:
                    open(raw, "wb").write(r.read())
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-t", "20", "-ac", "2", "-ar", "48000",
                                "-af", "loudnorm=I=-20:TP=-2,afade=t=in:d=0.3,afade=t=out:st=19:d=1", out], check=True)
                os.remove(raw)
                artist = re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()
                credits.append(f"{nhom}: {p['title']} - {artist} - {lic} - https://commons.wikimedia.org/wiki/{urllib.parse.quote(p['title'].replace(' ', '_'))}")
                print("ok", nhom, p["title"], lic, flush=True)
                done = True
                break
            except Exception as e:
                print("loi", nhom, p.get("title"), e, flush=True)
        if done:
            break
    if not done:
        print("khong co", nhom, flush=True)
open("am-thanh/NGUON.txt", "a", encoding="utf-8").write("\n".join(credits) + "\n")
