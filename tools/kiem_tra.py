"""Thu cac Space video AI mien phi tren Hugging Face: in API va tao thu 1 clip tu anh."""
import os, sys, time, json, shutil, traceback
from gradio_client import Client, handle_file
img = "kling-src/tap-12/c05-bac-mo-nap-hom-hoi.jpg"
prompt = "The wooden box lid is open, cold white vapour rises and curls in the hot noon air over the ice pops, very slow push-in. No faces, no text."
os.makedirs("bao-cao", exist_ok=True)
for sp in ["zerogpu-aoti/wan2-2-fp8da-aoti-faster", "Lightricks/ltx-video-distilled"]:
    print("=====", sp, flush=True)
    try:
        c = Client(sp, verbose=False)
        api = c.view_api(return_format="dict", print_info=False)
        for name, ep in api["named_endpoints"].items():
            print(name, [(p["parameter_name"], p.get("parameter_default"), p["python_type"]["type"]) for p in ep["parameters"]])
    except Exception as e:
        print("loi ket noi", e); continue
