"""Thu lay tieng dong CC0 tu Wikimedia Commons cho mot kich ban."""
import os, shutil, subprocess, glob
os.makedirs("jobs/t", exist_ok=True); os.makedirs("bao-cao", exist_ok=True)
shutil.copy(glob.glob("tap-pov/tap-22-*.json")[0], "jobs/t/script.json")
r = subprocess.run(["python3", "scripts/sfx_commons.py", "jobs/t", "jobs/sfx"], capture_output=True, text=True)
print(r.stdout, r.stderr[-2000:])
print(os.listdir("jobs/sfx"))
