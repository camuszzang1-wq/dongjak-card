"""특정건축물 양성화 A4 4쪽 홍보물 — 편집 가능한 PPTX 생성.
실행: python3 src/build.py  → out/*.pptx
"""
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Mm, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE_DASH_STYLE as DASH, MSO_PATTERN

sys.path.insert(0, str(Path(__file__).parent))
from kit import *  # noqa

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)


def CH(name):
    """캐릭터 그림: 캔바 장면(assets/canva)이 있으면 그것을, 없으면 SVG 그림을 쓴다."""
    c = A / "canva" / f"{name}.png"
    return c if c.exists() else A / f"{name}.png"
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v1"

prs = Presentation()
prs.slide_width, prs.slide_height = Mm(210), Mm(297)
BLANK = prs.slide_layouts[6]


def new_page(n, title, sub=None):
    s = prs.slides.add_slide(BLANK)
    S = s.shapes
    rect(S, 0, 0, 210, 6, NAVY, name="상단 띠")
    text(S, 12, 8.5, 130, 6, "동작구 특정건축물 양성화 안내", 11, GRAY, True)
    text(S, 158, 8.5, 40, 6, f"{n} / 4", 11, GRAY, True, "r")
    text(S, 12, 14, 186, 12, title, 23, NAVY, True, name="쪽 제목")
    if sub:
        text(S, 12, 26.5, 186, 12, sub, 13, INK, name="쪽 안내")
    return s, S


def head(S, x, y, w, t, color=NAVY, size=16, mark=None):
    """섹션 제목: 왼쪽 막대 + 글자 + 밑줄"""
    rect(S, x, y + 0.8, 2.2, 7, color)
    text(S, x + 3.5, y - 0.3, w - 4, 9, t, size, color, True, acc=DATE)
    line(S, x, y + 9, x + w, y + 9, LINE, 0.75)


# ═════════════════════════ 1쪽 ═════════════════════════
def page1():
    s, S = new_page(1, "오래된 우리 집, 적법하게 쓸 수 있을까요?",
                    "**양성화**란? 기준에 맞는 위반건축물을 한시적으로 **신고·심사**해, 적법하게 **사용승인**받을 수 있도록 하는 제도입니다.")

    # ── 골목의 두 집 ──
    for px, tag in ((12, "A집"), (108, "B집")):
        rrect(S, px, 40, 90, 58, PAPER, None, r=0.06)
        box(S, px + 2.5, 42.5, 24, 6, f"{tag} · 예시", NAVY, None, size=11, color=WHITE, bold=True, r=0.5)

    # A집: 단독주택 + 옥상방
    pic(S, CH("grandpa_photo"), 13, 54, h=43)
    g = group(S, "A집 그림"); G = g.shapes
    rect(G, 52, 74, 42, 20, RES_L, INK)                       # 2층 주택 본체(주거용)
    rect(G, 52, 84, 42, 0.01, None, INK, lw=0.75)
    for wx in (56, 70, 84):
        rect(G, wx, 77, 6, 5, WHITE, INK, lw=0.75)
    rect(G, 74, 87, 6, 7, WHITE, INK, lw=0.75)
    rect(G, 58, 63, 18, 11, RES_L, INK, dash=DASH.DASH, lw=1.5)    # 옥상방
    rect(G, 62, 66, 5, 4, WHITE, INK, lw=0.75)
    line(G, 48, 94, 98, 94, INK, 1.5)
    text(S, 77, 63, 24, 12, "옥상방\n(허가 없이)", 11, INK, True, spacing=1.0)
    bubble(S, 40, 44.5, 58, 13, "몇 해 전 허가 없이 지은\n옥상방, 이것도 될까?", (46, 62), size=12)

    # B집: 1층 가게였던 공간에서 생활
    g = group(S, "B집 그림"); G = g.shapes
    rect(G, 118, 64, 44, 15, RES_L, INK)                       # 2층 주택
    for wx in (122, 136, 150):
        rect(G, wx, 67, 6, 5, WHITE, INK, lw=0.75)
    rect(G, 118, 79, 44, 15, RES_L, INK)                       # 1층(가게→주택)
    for i in range(4):
        rect(G, 118 + i * 11, 79, 11, 3.2, OTH if i % 2 == 0 else WHITE, INK, lw=0.75)  # 남은 차양
    rect(G, 122, 84, 13, 8, WHITE, INK, lw=0.75)               # 커튼 달린 창
    poly(G, [(122, 84), (126, 84), (123, 92)], "F6C6D3", None)
    poly(G, [(135, 84), (131, 84), (134, 92)], "F6C6D3", None)
    rect(G, 150, 85, 7, 9, WHITE, INK, lw=0.75)
    line(G, 114, 94, 166, 94, INK, 1.5)
    pic(S, CH("grandma_box"), 166, 54, h=43)
    bubble(S, 137, 43.5, 56, 13, "가게로 허가받은 1층,\n지금은 여기서 살아요.", (180, 59), size=12)

    # ── 확인 대상 4가지 ──
    text(S, 12, 100, 186, 7, "**허가·신고나 사용승인 없이** 이렇게 지은 건물이 확인 대상입니다", 13, NAVY)
    chips = [
        ("허가·신고 없이\n건축", "build"),
        ("대수선\n(크게 고친 경우)", "fix"),
        ("용도변경\n(가게→주택 등)", "use"),
        ("허가는 받았지만\n사용승인 없음", "noapp"),
    ]
    cw = 45; gap = 2.67
    for i, (t, k) in enumerate(chips):
        cx = 12 + i * (cw + gap)
        rrect(S, cx, 108, cw, 17, WHITE, LINE, r=0.15, lw=1)
        gi = cx + 2.5
        if k == "build":
            ic_house(S, gi, 110, 12)
            shape(S, MSO_SHAPE.MATH_PLUS, gi + 7, 109, 6, 6, OWN)
        elif k == "fix":
            ic_house(S, gi, 110, 12)
            ic_hammer(S, gi + 5, 109.5, 8)
        elif k == "use":
            ic_shop(S, gi - 1.5, 112, 6)
            line(S, gi + 4.7, 115, gi + 6.6, 115, INK, 1.25, end="triangle", size="sm")
            ic_house(S, gi + 6.8, 111.5, 6.5, RES_L)
        else:
            ic_doc(S, gi, 110, 12, lines=2)
            check(S, gi + 2.2, 117.5, 4, OWN)
            oval(S, gi + 6.5, 116.5, 5, 5, None, GRAY, lw=1.25, dash=DASH.DASH)
        text(S, cx + 15.5, 108.5, cw - 16, 16, t, 12, INK, True, anchor="m", spacing=1.0)

    # ── ① 기준일 ──
    head(S, 12, 129, 186, "언제부터? 기준일 ^^2023년 12월 31일^^")
    # 같은 1층 공간: 전 → 후 (같은 시점·같은 틀)
    def room(x, y, after):
        g = group(S, "1층 공간 " + ("지금(주택)" if after else "예전(가게)")); G = g.shapes
        rect(G, x, y, 36, 24, RES_L if after else OTH_L, INK)
        line(G, x, y + 18, x + 36, y + 18, INK, 0.75)         # 바닥선
        if not after:
            rect(G, x + 3, y + 4, 12, 14, WHITE, INK, lw=1)       # 진열대
            for k in range(3):
                line(G, x + 3, y + 8 + k * 4, x + 15, y + 8 + k * 4, INK, 0.75)
                rect(G, x + 4 + k * 3.4, y + 5.2 + k * 4, 2.4, 2.6, [YEL, "7FB3D5", WARN][k], None)
            rect(G, x + 19, y + 11, 14, 7, OTH, INK, lw=1)        # 판매대
            rect(G, x + 23, y + 7.5, 6, 3.5, "8A94A0", INK, lw=0.75)  # 계산기
        else:
            rect(G, x + 2.5, y + 11, 15, 5, WHITE, INK, lw=1)     # 침대
            rect(G, x + 2.5, y + 8, 3, 10, RES, None)
            rect(G, x + 6, y + 9.5, 4, 2.5, WHITE, INK, lw=0.75)
            rect(G, x + 2.5, y + 16, 15, 2, RES, None)
            rect(G, x + 21, y + 11, 12, 1.6, "B98E58", INK, lw=0.75)  # 식탁
            line(G, x + 22.5, y + 12.6, x + 22.5, y + 18, INK, 1.25)
            line(G, x + 31.5, y + 12.6, x + 31.5, y + 18, INK, 1.25)
            oval(G, x + 25, y + 8.5, 4, 2.5, WHITE, INK, lw=0.75)
        return g

    text(S, 14, 140, 82, 6, "B집 1층, 같은 공간", 12, GRAY, True)
    room(14, 146, False)
    line(S, 51.5, 158, 57.5, 158, INK, 2, end="triangle")
    room(59, 146, True)
    text(S, 14, 170.5, 36, 6, "예전: **가게**", 12, OTH, align="c")
    text(S, 59, 170.5, 36, 6, "지금: **주택**", 12, RES, align="c")

    # 시간축
    ty = 184
    line(S, 14, ty, 196, ty, GRAY, 2.5, end="triangle")
    dx = 116
    rect(S, dx, ty - 1.25, 79, 2.5, "D5DAE1")
    line(S, dx, 137.5, dx, ty + 4, DATE, 2.25, dash=DASH.DASH)
    ic_calendar(S, dx - 7, 139, 14)
    text(S, dx + 8.5, 139, 36, 14, "^^기준일^^\n**2023.12.31**", 14, INK, acc=DATE, spacing=1.0)
    text(S, dx - 22, ty - 7, 21, 6, "◀ 이전", 11, GRAY, True, "r")
    text(S, dx + 1, ty + 2.5, 21, 6, "이후 ▶", 11, GRAY, True)
    # 축 위 표시: A 완공 / B 주택 사용 시작 (둘 다 기준일 이전 예시)
    oval(S, 30 - 2.2, ty - 2.2, 4.4, 4.4, INK, WHITE, lw=1)
    text(S, 12, ty + 2.5, 40, 6, "A집 옥상방 완공", 11, INK, True, "c")
    oval(S, 94 - 2.2, ty - 2.2, 4.4, 4.4, RES, WHITE, lw=1)
    path(S, [(77, 176.5), (77, 179), (94, 179), (94, ty - 2.6)], RES, 1.25, end="triangle", size="sm")
    text(S, 70, ty + 2.5, 46, 6, "B집 주택으로 사용 시작", 11, RES, True, "c")
    # 조건 글
    text(S, 122, 154, 75, 26,
         "기준일 당시 **사실상 완공**된\n**주거용 건축물**을 살펴봅니다.\n"
         "가게(근린생활시설)로 허가받아\n주택으로 쓴다면 → 기준일 **이전부터**\n주택으로 사용했어야 합니다.",
         12, INK, spacing=1.05, para_space=0)

    # ── ② 주거용 50% ──
    head(S, 12, 197, 186, "얼마나 주거용? 건물 전체 연면적의 ^^50% 이상^^", )
    box(S, 14, 208, 40, 6, "예시 건물 · 예시 수치", "E5E7EB", None, size=11, color=INK, bold=True, r=0.5)
    k = 0.5  # mm per ㎡
    bx = 16; y2 = 217; y1 = 231; fh = 14
    rect(S, bx, y2, 80 * k, fh, RES_L, INK)
    text(S, bx, y2, 80 * k, fh, "2층 주택\n80㎡", 12, INK, True, "c", "m", spacing=1.0)
    rect(S, bx, y1, 70 * k, fh, OTH_L, INK)
    text(S, bx, y1, 70 * k, fh, "1층 가게\n70㎡", 12, INK, True, "c", "m", spacing=1.0)
    sconv = rect(S, bx + 70 * k, y1, 50 * k, fh, RES_L, INK)
    hatch(sconv, "9CCFB1", RES_L)
    text(S, bx + 70 * k, y1, 50 * k, fh, "가게→주택\n50㎡", 12, INK, True, "c", "m", spacing=1.0)
    line(S, bx - 2, y1 + fh, bx + 120 * k + 2, y1 + fh, INK, 1.5)
    text(S, bx + 81 * k + 1, y2 + 2, 24, 10, "← 층마다\n넓이가 달라요", 11, GRAY, spacing=1.0)

    # 계산 도식
    cx0 = 98
    text(S, cx0, 207, 100, 7, "**연면적** = 각 층 바닥 넓이의 합", 13, NAVY)
    text(S, cx0, 213.5, 100, 7, "1층 120㎡ + 2층 80㎡ = **200㎡**", 13, INK)
    bar_x, bar_y, bar_w, bar_h = cx0, 227, 98, 10
    kk = bar_w / 200
    rect(S, bar_x, bar_y, 80 * kk, bar_h, RES_L, INK)
    text(S, bar_x, bar_y, 80 * kk, bar_h, "2층 주택 80", 11, INK, True, "c", "m")
    b2 = rect(S, bar_x + 80 * kk, bar_y, 50 * kk, bar_h, RES_L, INK); hatch(b2, "9CCFB1", RES_L)
    text(S, bar_x + 80 * kk, bar_y, 50 * kk, bar_h, "바꾼 50", 11, INK, True, "c", "m")
    rect(S, bar_x + 130 * kk, bar_y, 70 * kk, bar_h, OTH_L, INK)
    text(S, bar_x + 130 * kk, bar_y, 70 * kk, bar_h, "가게 70", 11, INK, True, "c", "m")
    mx = bar_x + bar_w / 2
    line(S, mx, bar_y - 3, mx, bar_y + bar_h + 3, WARN, 2, dash=DASH.SQUARE_DOT)
    text(S, mx - 12, bar_y - 7.5, 24, 5, "절반(50%)", 11, WARN, True, "c")
    poly(S, [(bar_x, bar_y + bar_h + 1.5), (bar_x, bar_y + bar_h + 3.5), (bar_x + 130 * kk, bar_y + bar_h + 3.5),
             (bar_x + 130 * kk, bar_y + bar_h + 1.5)], None, RES, lw=1.75, close=False)
    text(S, bar_x, bar_y + bar_h + 4, 100, 7, "^^주거용 80 + 50 = 130㎡ (65%)^^ → 50% 이상", 13, INK, True, acc=RES)
    text(S, 14, 247.5, 82, 12, "가게를 **주거용으로 바꾼 부분**(빗금)도\n주거용 면적에 넣어요.", 12, INK, spacing=1.05)
    text(S, cx0, 251.5, 100, 12, "층 수가 아니라 **바닥 넓이**로 따집니다.\n(예: 2층 80㎡만 주택이면 40% → 50% 미만)", 12, INK, spacing=1.05)

    # ── 다른 요건 ──
    rrect(S, 12, 264, 186, 24, PAPER, None, r=0.12)
    text(S, 15, 265.5, 180, 7, "날짜·면적만으로 끝나지 않아요 — **법 제6조의 다른 요건**도 충족해야 합니다", 13, NAVY)
    items = [("땅 사용권리", ic_land), ("도로", ic_road), ("안전", ic_shield), ("소방", ic_extinguisher), ("체납", ic_bill)]
    for i, (t, f) in enumerate(items):
        ix = 16 + i * 36
        f(S, ix, 274, 10)
        text(S, ix + 11, 275.5, 24, 7, t, 13, INK, True)
    text(S, 16 + 4 * 36 + 20, 275.5, 18, 7, "등 확인", 12, GRAY)


exec(open(Path(__file__).parent / "pages234.py", encoding="utf-8").read())

page1()
page2()
page3()
page4()
fn = OUT / f"동작구_양성화_그림중심_4쪽_{VERSION}.pptx"
prs.save(fn)
print(fn)
