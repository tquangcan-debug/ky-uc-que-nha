"""Gop: lay script.json ban dung (co sfx_credits) + meta/tieu de moi nhat tu tap-pov. Dung: gop_meta.py DICH NGUON"""
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
src = json.load(open(sys.argv[2], encoding="utf-8"))
sfx = d.get("meta", {}).get("sfx_credits")
vc = d.get("meta", {}).get("voice_credit")
d["meta"], d["title"] = src["meta"], src["title"]
if vc:
    d["meta"]["voice_credit"] = vc
if sfx:
    d["meta"]["sfx_credits"] = sfx
json.dump(d, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
