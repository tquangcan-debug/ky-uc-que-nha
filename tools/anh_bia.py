"""Ghep anh bia cac video ghi trong lenh/anh-bia.txt thanh mot tam de xem kieu hinh: bao-cao/anh-bia.jpg"""
import io, urllib.request
from PIL import Image
ids = open("lenh/anh-bia.txt").read().split()
W, H, C = 180, 320, 12
t = Image.new("RGB", (W * C, H * ((len(ids) + C - 1) // C)))
for n, i in enumerate(ids):
    for ten in ("oardefault", "hqdefault"):
        try:
            a = Image.open(io.BytesIO(urllib.request.urlopen(f"https://i.ytimg.com/vi/{i}/{ten}.jpg", timeout=20).read())).convert("RGB")
        except OSError:
            continue
        a.thumbnail((W, H))
        t.paste(a, (W * (n % C), H * (n // C)))
        break
t.save("bao-cao/anh-bia.jpg", quality=80)
