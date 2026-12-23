"""Gan tieng dong that cho tung canh tu thu vien am-thanh/ (lay tu Wikimedia Commons: CC0, Public domain, CC BY).

Dung: python sfx_commons.py JOB_DIR SFX_DIR
- Chep am-thanh/*.mp3 vao SFX_DIR.
- Canh chua co "sfx": suy loai tieng dong tu prompt (hoac "sfx_query" = ten nhom) va gan vao.
- Ghi meta.sfx_credits (ghi nguon ban CC BY) vao JOB_DIR/script.json de yt_upload them vao mo ta.
"""
import json, os, re, shutil, sys

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "am-thanh")
MAP = [
    (("charcoal", "embers", "brazier", "flames", "hearth", "straw fire", "stove"), "lua_chay"),
    (("rain",), "mua"),
    (("bicycle bell", "chrome bell"), "chuong_xe_dap"),
    (("cathedral", "church"), "chuong_nha_tho"),
    (("choir", "singing"), "dan_hat_nha_tho"),
    (("firecracker",), "phao_tet"),
    (("writing", "handwriting", "notebook"), "but_viet"),
    (("river", "boat", "pond"), "song_que"),
    (("splash", "water", "basin", "well"), "nuoc"),
    (("boiling", "kettle"), "nuoc_soi"),
    (("frying", "cooking", "wok"), "tieng_bep"),
    (("schoolyard", "children run", "playing", "skipping", "kick"), "tre_choi"),
    (("bamboo", "tree", "trees", "breeze"), "la_cay"),
]


def main():
    job, sfx_dir = sys.argv[1], sys.argv[2]
    os.makedirs(sfx_dir, exist_ok=True)
    have = {f[:-4] for f in os.listdir(LIB) if f.endswith(".mp3")} if os.path.isdir(LIB) else set()
    for h in have:
        shutil.copy(os.path.join(LIB, h + ".mp3"), os.path.join(sfx_dir, "tv_" + h + ".mp3"))
    credits = {}
    if os.path.exists(os.path.join(LIB, "NGUON.txt")):
        for line in open(os.path.join(LIB, "NGUON.txt"), encoding="utf-8"):
            if ":" in line:
                k, v = line.split(":", 1)
                credits[k.strip()] = v.strip()
    path = os.path.join(job, "script.json")
    sc = json.load(open(path, encoding="utf-8"))
    used = []
    for i, c in enumerate(sc["clips"]):
        if c.get("sfx") and not c.get("sfx_query"):
            continue
        g = c.get("sfx_query")
        if g not in have and ("today" in c["prompt"] or c.get("cta")):
            continue
        if g not in have:
            low = c["prompt"].lower()
            g = next((v for keys, v in MAP if v in have and used.count(v) < 3 and any(re.search(r'\b' + re.escape(k), low) for k in keys)), None)
        if g:
            c["sfx"] = "tv_" + g
            used.append(g)
            print(f"canh {i}: {g}")
    cred = [credits[g] for g in dict.fromkeys(used) if g in credits and "cc by" in credits[g].lower()]
    if cred:
        sc.setdefault("meta", {})["sfx_credits"] = "Âm thanh (Wikimedia Commons): " + "; ".join(
            x.split(" - https")[0].replace("File:", "") for x in cred)
    json.dump(sc, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
