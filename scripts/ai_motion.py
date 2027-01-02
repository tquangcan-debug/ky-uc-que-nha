"""Tao canh chuyen dong that bang video AI mien phi (Wan 2.2 I2V tren Hugging Face Space, ZeroGPU).

Dung: python ai_motion.py JOB_DIR
Doc JOB_DIR/script.json muc "kling" [{clip, prompt}], anh JOB_DIR/images/clip_XX.png,
ghi JOB_DIR/motion/clip_XX.mp4. Canh co so thu tu nho nhat lam truoc (3 giay dau can chuyen dong).
Het han muc mien phi thi dung lai, cac canh con lai pov.py tu dung anh dong.
"""
import json, os, sys, shutil, time
from gradio_client import Client, handle_file

SPACES = [s for s in os.environ.get("AI_VIDEO_SPACES", "zerogpu-aoti/wan2-2-fp8da-aoti-faster").split(",") if s]
NEG = ("faces, close-up face, distorted face, deformed hands, text, subtitles, logo, watermark, modern objects, "
       "motorbike, static, blurry, low quality, bright saturated colors, overexposed")


def main():
    job = sys.argv[1]
    sc = json.load(open(os.path.join(job, "script.json"), encoding="utf-8"))
    # 27/12: video AI hay lam meo nguoi khi nguoi cu dong (thua tay, gay chan) -> chi cho canh dong
    # khi canh KHONG co nguoi o gan; canh co nguoi dung anh tinh + may troi (an toan).
    import re
    NGUOI = re.compile(r"\b(boy|boys|girl|girls|man|men|woman|women|child|children|kid|kids|mother|father|grandmother|grandfather|brother|brothers|sister|people|villagers|students|crowd|person|family|neighbours)\b", re.I)
    VO = re.compile(r"\b(broken|breaks?|breaking|smashed|shards?|spill\w*|falls?|falling|cracked|shatter\w*)\b", re.I)
    def an_toan(p):
        if VO.search(p):
            return False
        return not NGUOI.search(p)
    items = sorted([k for k in sc.get("kling", []) if not sc["clips"][int(k["clip"])].get("no_motion") and (sc.get("motion_people") or an_toan(sc["clips"][int(k["clip"])]["prompt"]))],
                   key=lambda k: k["clip"])
    have = {int(k["clip"]) for k in items}
    # con han muc thi lam them cac canh khac (chuyen dong nhe, tu nhien), uu tien canh dau video
    for i, c in enumerate(sc["clips"]):
        if i not in have and not c.get("no_motion") and not c.get("cta") and "today" not in c["prompt"] and an_toan(c["prompt"]):
            items.append({"clip": i, "prompt": "Subtle natural motion in the scene: " + c["prompt"] +
                          ". Gentle slow camera movement, light breeze, realistic. No faces, no text."})
    os.makedirs(os.path.join(job, "motion"), exist_ok=True)
    clients = {}
    done, quota = 0, False
    for it in items:
        i = int(it["clip"])
        out = os.path.join(job, "motion", f"clip_{i:02d}.mp4")
        img = os.path.join(job, "images", f"clip_{i:02d}.png")
        if os.path.exists(out) or not os.path.exists(img):
            continue
        secs = min(float(sc["clips"][i].get("seconds", sc.get("clip_seconds", 5))), 5.0)
        ok = False
        for sp in SPACES:
            try:
                c = clients.get(sp) or Client(sp, verbose=False)
                clients[sp] = c
                t = time.time()
                r = c.predict(input_image=handle_file(img), prompt=it["prompt"], negative_prompt=NEG, steps=6,
                              duration_seconds=float(os.environ.get('AI_CLIP_SECONDS', '3.5')), randomize_seed=True, api_name="/generate_video")
                v = r[0] if isinstance(r, (list, tuple)) else r
                v = v.get("video", v) if isinstance(v, dict) else v
                shutil.copy(v, out)
                print(f"motion clip {i}: ok ({sp}, {time.time() - t:.0f}s)", flush=True)
                ok, done = True, done + 1
                break
            except Exception as e:
                msg = repr(e)
                print(f"motion clip {i}: {sp} loi: {msg[:300]}", flush=True)
                quota = quota or "quota" in msg.lower()
        if not ok and quota:
            print("het han muc video AI mien phi hom nay, cac canh con lai dung anh dong", flush=True)
            break
    print(json.dumps({"motion_clips": done}))


if __name__ == "__main__":
    main()
