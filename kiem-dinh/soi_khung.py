"""Xep khung hinh thanh bang anh de ban kiem tra xem.

Dung: python3 kiem-dinh/soi_khung.py THU_MUC_TAP THU_MUC_RA
THU_MUC_TAP la tap-N o nhanh thanh-pham (youtube.mp4, script.json, motion.txt).
Canh dong AI: 6 khung, nhan do. Canh anh tinh: 1 khung (canh mo dau 2 khung).
Can ffmpeg, numpy, pillow >= 10.1.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, COT, HANG = 360, 640, 5, 5, 2


def main(tap, ra):
    os.makedirs(ra, exist_ok=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(tap, "youtube.mp4"), "-vf", f"fps={FPS},scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    khung = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    so_canh = len(json.load(open(os.path.join(tap, "script.json"), encoding="utf-8"))["clips"])
    mt = os.path.join(tap, "motion.txt")
    dong = {int(x[5:7]) for x in open(mt).read().split()} if os.path.exists(mt) else set()
    # moi cho doi canh la mot dinh chenh lech giua hai khung cach nhau 0,6 giay
    nho = khung[:, ::16, ::16].astype(np.int16)
    lech = np.zeros(len(khung))
    for i in range(1, len(khung) - 2):
        lech[i] = np.abs(nho[i + 2] - nho[i - 1]).mean()
    lech[:12] = 0
    lech[-3 * FPS:] = 0
    cat = []
    for _ in range(so_canh):                      # so_canh canh + canh ket = so_canh cho cat
        i = int(lech.argmax())
        if lech[i] <= 0:
            break
        cat.append(i)
        lech[max(0, i - 11):i + 12] = 0
    moc = [0] + sorted(cat) + [len(khung) - 1]
    font, o = ImageFont.load_default(26), []
    for k in range(len(moc) - 1):
        a, b = moc[k] + 2, moc[k + 1] - 2
        ai = k in dong
        vi_tri = np.linspace(a, max(a, b), 6).astype(int) if ai else ([a, (a + b) // 2] if k == 0 else [(a + b) // 2])
        for i in vi_tri:
            im = Image.fromarray(khung[min(int(i), len(khung) - 1)])
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 170, 32), fill="red" if ai else "black")
            d.text((4, 2), f"c{k} {i / FPS:.1f}s" + (" AI" if ai else ""), fill="white", font=font)
            o.append(im)
    n = COT * HANG
    for p in range(0, len(o), n):
        g = o[p:p + n]
        bang = Image.new("RGB", (W * COT, H * -(-len(g) // COT)))
        for j, im in enumerate(g):
            bang.paste(im, (j % COT * W, j // COT * H))
        bang.save(os.path.join(ra, f"bang-{p // n}.jpg"), quality=88)
    print(f"{len(o)} khung, {-(-len(o) // n)} bang, {len(khung) / FPS:.1f} giay")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
