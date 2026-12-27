"""Cong kiem dinh: chi cho tai len dung file video da duoc cham DAT.

Dung: python3 kiem-dinh/cong.py tap-19 duong/dan/youtube.mp4
Ma thoat 0 = duoc dang. Khac 0 = khong duoc dang (in ly do).
Phieu ghi ma SHA-256 cua video, nen ban dung lai luon phai cham lai.
"""
import hashlib, os, re, sys


def kiem_tra(tap, video, thu_muc=os.path.dirname(os.path.abspath(__file__))):
    phieu = os.path.join(thu_muc, tap + ".md")
    if not os.path.exists(phieu):
        return False, "CHUA_CHAM"
    txt = open(phieu, encoding="utf-8").read()
    if re.findall(r"^KẾT LUẬN:\s*(.+?)\s*$", txt, re.M) != ["ĐẠT"]:
        return False, "KHONG_DAT"
    ma = re.findall(r"^MÃ VIDEO:\s*([0-9a-f]{64})\s*$", txt, re.M)
    h = hashlib.sha256()
    with open(video, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    if ma != [h.hexdigest()]:
        return False, "VIDEO_DA_DOI_CAN_CHAM_LAI"
    return True, "DAT"


if __name__ == "__main__":
    ok, ly_do = kiem_tra(sys.argv[1], sys.argv[2])
    print(sys.argv[1], ly_do)
    sys.exit(0 if ok else 1)
