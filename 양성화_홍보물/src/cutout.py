"""캔바 생성 그림(흰 배경) → 배경 투명 + 여백 잘라낸 PNG.
가장자리에서 이어진 흰색 영역만 지우므로 옷·종이 속 흰색은 남는다.
사용: python3 src/cutout.py 입력.png 출력.png
"""
import sys
from collections import deque
from PIL import Image


def cutout(src, dst, thr=236):
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    px = im.load()
    white = lambda p: p[0] >= thr and p[1] >= thr and p[2] >= thr
    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        i = y * w + x
        if seen[i]:
            continue
        seen[i] = 1
        if not white(px[x, y]):
            continue
        px[x, y] = (255, 255, 255, 0)
        if x > 0: q.append((x - 1, y))
        if x < w - 1: q.append((x + 1, y))
        if y > 0: q.append((x, y - 1))
        if y < h - 1: q.append((x, y + 1))
    bbox = im.getbbox()
    if bbox:
        pad = 6
        bbox = (max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(w, bbox[2] + pad), min(h, bbox[3] + pad))
        im = im.crop(bbox)
    im.save(dst)
    print(dst, im.size)


if __name__ == "__main__":
    try:
        cutout(sys.argv[1], sys.argv[2])
    except (IndexError, FileNotFoundError) as e:
        sys.exit(f"사용법: python3 src/cutout.py 입력.png 출력.png ({e})")
