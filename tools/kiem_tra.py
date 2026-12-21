"""Tao thu 1 clip video AI mien phi tu anh (Wan 2.2 roi LTX) de so chat luong va han muc."""
import os, time, shutil, traceback
from gradio_client import Client, handle_file
img = "kling-src/tap-12/c05-bac-mo-nap-hom-hoi.jpg"
prompt = "The wooden box lid is open, cold white vapour rises and curls in the hot noon air over the ice pops, very slow push-in. No faces, no text."
os.makedirs("bao-cao", exist_ok=True)
t = time.time()
try:
    c = Client("zerogpu-aoti/wan2-2-fp8da-aoti-faster", verbose=False)
    r = c.predict(input_image=handle_file(img), prompt=prompt, steps=6, duration_seconds=5, randomize_seed=True, api_name="/generate_video")
    print("wan ket qua:", r, round(time.time() - t), "giay")
    v = r[0] if isinstance(r, (list, tuple)) else r
    v = v.get("video", v) if isinstance(v, dict) else v
    shutil.copy(v, "bao-cao/thu-wan.mp4")
except Exception as e:
    print("wan loi:", repr(e)[:800])
t = time.time()
try:
    c = Client("Lightricks/ltx-video-distilled", verbose=False)
    r = c.predict(prompt=prompt, input_image_filepath=handle_file(img), height_ui=704, width_ui=416, mode="image-to-video", duration_ui=5, api_name="/image_to_video")
    print("ltx ket qua:", r, round(time.time() - t), "giay")
    v = r[0] if isinstance(r, (list, tuple)) else r
    v = v.get("video", v) if isinstance(v, dict) else v
    shutil.copy(v, "bao-cao/thu-ltx.mp4")
except Exception as e:
    print("ltx loi:", repr(e)[:800])
