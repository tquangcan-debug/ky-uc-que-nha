"""In ra trang thai cac nguon mien phi (chi in co/khong, khong in khoa)."""
import os, json, requests
E = os.environ.get
print("secrets:", {k: bool(E(k)) for k in ["ELEVENLABS_API_KEY","CF_ACCOUNT_ID","CF_API_TOKEN","YT_TOKEN_JSON","YT_CLIENT_SECRET_JSON"]})
if E("ELEVENLABS_API_KEY"):
    try:
        r = requests.get("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": E("ELEVENLABS_API_KEY")}, timeout=30)
        d = r.json()
        print("elevenlabs:", r.status_code, {k: d.get(k) for k in ["tier","character_count","character_limit","next_character_count_reset_unix","status"]})
    except Exception as e: print("elevenlabs loi", e)
if E("CF_API_TOKEN"):
    try:
        r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{E('CF_ACCOUNT_ID')}/ai/run/@cf/black-forest-labs/flux-2-klein-4b",
            headers={"Authorization": "Bearer " + E("CF_API_TOKEN")}, files={"prompt": (None, "a bamboo hedge"), "width": (None, "256"), "height": (None, "256")}, timeout=60)
        print("cloudflare:", r.status_code, r.text[:200] if r.status_code != 200 else "ok")
    except Exception as e: print("cloudflare loi", e)
if E("YT_TOKEN_JSON"):
    try:
        info = json.loads(E("YT_TOKEN_JSON"))
        cid, cs = info.get("client_id"), info.get("client_secret")
        if not cid and E("YT_CLIENT_SECRET_JSON"):
            c = json.loads(E("YT_CLIENT_SECRET_JSON")); c = c.get("installed") or c.get("web"); cid, cs = c["client_id"], c["client_secret"]
        r = requests.post("https://oauth2.googleapis.com/token", data={"client_id": cid, "client_secret": cs, "refresh_token": info.get("refresh_token"), "grant_type": "refresh_token"}, timeout=30)
        print("yt refresh:", r.status_code, r.json().get("error"))
    except Exception as e: print("yt loi", e)
for sp in ["Lightricks/ltx-video-distilled", "zerogpu-aoti/wan2-2-fp8da-aoti-faster", "multimodalart/wan2-1-fast"]:
    try:
        r = requests.get(f"https://huggingface.co/api/spaces/{sp}", timeout=30)
        d = r.json(); print("space", sp, r.status_code, d.get("runtime", {}).get("stage"), d.get("runtime", {}).get("hardware", {}).get("current"))
    except Exception as e: print("space loi", sp, e)
