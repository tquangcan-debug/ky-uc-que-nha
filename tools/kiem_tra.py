"""Xem cach tim am thanh tren BigSoundBank."""
import urllib.request, re
UA = {"User-Agent": "Mozilla/5.0"}
for u in ["https://bigsoundbank.com/search?q=fire", "https://bigsoundbank.com/search.php?q=fire", "https://bigsoundbank.com/?s=fire"]:
    try:
        h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "ignore")
        print(u, len(h))
        print(sorted(set(re.findall(r'href="([^"]*(?:sound|detail)[^"]*)"', h)))[:25])
        print(sorted(set(re.findall(r'UPLOAD/mp3/(\d+)\.mp3', h)))[:25])
        print(re.findall(r'<title>(.*?)</title>', h))
    except Exception as e:
        print(u, "loi", e)
