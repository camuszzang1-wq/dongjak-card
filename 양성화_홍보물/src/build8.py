"""특정건축물 양성화 A4 6쪽 홍보물 (v8) — 큰 글자·적은 글·넘침 방지
핵심: 모든 글자는 '줄바꿈 없음'으로 넣고, 글자 폭을 최악 기준(한글 1em)으로 계산해
      상자보다 길면 글자 크기를 자동으로 줄인다. → PC 글꼴이 달라도 겹치지 않는다.
글꼴: 제목·큰 숫자 = HY헤드라인M, 본문 = 맑은 고딕
실행: python3 src/build8.py v8
"""
import re, sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Mm, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE as DASH

sys.path.insert(0, str(Path(__file__).parent))
import kit
from kit import (rect, rrect, oval, hatch, poly, line, path, pic, icon, badge, tint, shape, rgb,
                 WHITE, RES, OTH, WARN, DATE, OWN, ARC, GOV)

BF, HF = "맑은 고딕", "HY헤드라인M"
kit.FONT = BF
ROOT = Path(__file__).resolve().parent.parent
CM, CV, OUT = ROOT / "assets" / "comic", ROOT / "assets" / "canva", ROOT / "out"
VER = sys.argv[1] if len(sys.argv) > 1 else "v8"
NAVY, INK, GRAY, LINE, PAPER = "16294A", "1F2329", "5B6472", "D5DAE1", "F3F5F8"
X0, W, LS = 14, 182, 1.25
MM = 0.3528  # 1pt = 0.3528mm

prs = Presentation()
prs.slide_width, prs.slide_height = Mm(210), Mm(297)
TOK = re.compile(r"(\*\*|\^\^)")


# ── 글자 폭 계산(최악 기준) ──────────────────────
def _cw(ch):
    o = ord(ch)
    if o >= 0x1100 or ch in "—→▶㎡「」·…":
        return 0.5 if ch == "·" else 1.0
    if ch == " ":
        return 0.36
    if ch in ".,:;'!|()[]":
        return 0.42
    if ch.isdigit():
        return 0.62
    return 0.68


def width(t, size, bold=False):
    """여러 줄 중 가장 긴 줄의 폭(mm)."""
    k = 1.05 if (bold or "**" in t) else 1.0
    return max(sum(_cw(c) for c in TOK.sub("", ln)) for ln in t.split("\n")) * size * MM * k


def fit(t, size, maxw, bold=False, lo=11):
    while width(t, size, bold) > maxw:
        size -= 0.5
        if size < lo:
            raise ValueError(f"글이 너무 김({maxw:.0f}mm): {t}")
    return size


def L(S, x, y, t, size=14, color=INK, bold=False, align="l", w=None, h=None, font=None, acc=None, lo=11):
    """줄바꿈 없는 글상자. w가 있으면 그 폭에 맞게 글자 크기를 줄이고, h가 있으면 세로 가운데."""
    if w is None:
        w = width(t, size, bold) + 1
    else:
        size = fit(t, size, w, bold, lo)
    n = t.count("\n") + 1
    th = n * size * LS * MM
    if h:
        y += (h - th) / 2
    tb = S.add_textbox(Mm(x), Mm(y), Mm(w), Mm(th)); tf = tb.text_frame
    tf.word_wrap = False; tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    b, a = bold, False
    for i, ln in enumerate(t.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.line_spacing = Pt(round(size * LS, 1))
        for part in TOK.split(ln):
            if part == "**": b = not b; continue
            if part == "^^": a = not a; continue
            if part:
                r = p.add_run(); r.text = part
                kit._font(r, size, b, (acc or color) if a else color, font=font)
    return size


def HL(S, x, y, t, size, color=NAVY, align="l", w=None, h=None, acc=None):
    """제목·큰 숫자(HY헤드라인M)"""
    return L(S, x, y, t, size, color, False, align, w, h, font=HF, acc=acc)


def card(S, x, y, w, h, fill=PAPER, ln=None, r=0.08, **k):
    return rrect(S, x, y, w, h, fill, ln, r=r, **k)


def pill(S, x, y, t, size=12.5, fill=NAVY, color=WHITE, pad=3.5, bold=True, w=None):
    """글 길이에 맞춰 폭이 정해지는 알약 라벨. 반환: 폭"""
    w = w or width(t, size, bold) + pad * 2
    h = size * LS * MM + 3
    rrect(S, x, y, w, h, fill, None, r=0.5)
    L(S, x, y, t, size, color, bold, "c", w, h)
    return w


def say(S, x, y, t, tip, size=13, w=None):
    """말풍선: 글 길이에 맞춰 크기 결정. (x,y)=왼쪽 위"""
    w = w or width(t, size, True) + 9
    h = (t.count("\n") + 1) * size * LS * MM + 6
    kit.bubble(S, x, y, w, h, "", tip, fill=WHITE, line_c=INK)
    L(S, x, y, t, size, INK, True, "c", w, h)
    return w, h


def dot(S, x, y, n, s=8, fill=NAVY):
    oval(S, x, y, s, s, fill)
    L(S, x, y, str(n), s * 1.6, WHITE, True, "c", s, s)


def panel(S, img, x, y, w, h):
    pic(S, img, x, y, w=w, h=h); rect(S, x, y, w, h, None, INK, lw=2)


def excl(S, x, y, t, size=16):
    """제외 표시: ✕ 원 아이콘 + 글자"""
    icon(S, "x-circle", x, y, 9, WARN)
    L(S, x + 10.5, y, t, size, WARN, True, h=9)
    return 10.5 + width(t, size, True)


def page(n, title, kicker=None, tsize=28):
    s = prs.slides.add_slide(prs.slide_layouts[6]); S = s.shapes
    rect(S, 0, 0, 210, 5, NAVY)
    L(S, X0, 9, "동작구 특정건축물 양성화 안내", 11, GRAY, True)
    L(S, X0, 9, f"{n} / 6", 11, GRAY, True, "r", W)
    if kicker:
        pill(S, X0, 16, kicker, 12.5, OWN, WHITE)
    HL(S, X0, 26 if kicker else 17, title, tsize, NAVY, w=W)
    return S


# ═════ 1쪽: 3컷 — 우리 집도 될까? ═════
def p1():
    S = page(1, "우리 집도 양성화 될까?", None, 34)
    L(S, X0, 33.5, "기준에 맞는 위반건축물을 한시적으로 **신고·심사**해 적법하게 **사용승인**받도록 하는 제도", 12.5, INK, w=W)
    rrect(S, X0, 40, W, 9.5, tint(WARN, .86), None, r=0.3)
    icon(S, "warning-circle", X0 + 3, 41.2, 7, WARN)
    L(S, X0 + 12, 40, "**신고만으로 승인이 보장되지는 않아요** · 서류 검토와 심의를 거쳐 최종 결정", 12.5, INK, w=W - 14, h=9.5)
    y1 = 52; h1 = 100
    pic(S, CM / "p1_c1_wide.png", X0, y1, w=W, h=W / 1.65)   # 110mm
    h1 = W / 1.65
    rect(S, X0, y1, W, h1, None, INK, lw=2)
    dot(S, X0 + 3, y1 + 3, 1)
    say(S, X0 + 52, y1 + 4, "허가 없이 지은 옥상방인데…", (X0 + 30, y1 + 46), 14)
    say(S, X0 + 66, y1 + 22, "가게를 집으로 쓰고 있는데…", (X0 + 134, y1 + 55), 14)
    y2 = y1 + h1 + 3; pw = (W - 3) / 2; ph = pw / 1.6
    panel(S, CM / "p1_c2_crop.png", X0, y2, pw, ph); dot(S, X0 + pw - 11, y2 + 3, 2)
    say(S, X0 + 3, y2 + 3, "언제부터, 얼마나\n집으로 썼는지 봐요", (X0 + 70, y2 + 27), 12.5)
    panel(S, CM / "p1_c3_crop.png", X0 + pw + 3, y2, pw, ph); dot(S, X0 + pw + 6, y2 + 3, 3)
    say(S, X0 + pw + 30, y2 + 3, "대상인지부터 확인해야지!", (X0 + pw + 58, y2 + 22), 12.5)
    # 신고 기간
    yb = y2 + ph + 4
    card(S, X0, yb, W, 22, tint(DATE, .8), r=0.15)
    badge(S, "calendar-dots", X0 + 5, yb + 3, 16, DATE, WHITE)
    L(S, X0 + 26, yb + 1.5, "신고 기간", 12.5, "7A4E0C", True)
    HL(S, X0 + 26, yb + 8, "2026.12.17. ~ 2028.6.16.", 25, INK, w=110)
    pill(S, X0 + W - 38, yb + 5.5, "18개월", 17, DATE, WHITE, w=32)
    # 대상 4가지
    yc = yb + 25
    L(S, X0, yc, "2023.12.31. 당시 사실상 완공된 주거용 건축물 중 이런 경우가 대상", 13, NAVY, True, w=W)
    items = [("hammer", "허가·신고 없이\n건축"), ("wrench", "허가·신고 없이\n대수선"),
             ("storefront", "허가·신고 없이\n용도변경"), ("file-text", "허가는 받고\n사용승인 못 받음")]
    cw = (W - 9) / 4
    for i, (ic, t) in enumerate(items):
        x = X0 + i * (cw + 3)
        card(S, x, yc + 8, cw, 26, PAPER)
        badge(S, ic, x + cw / 2 - 5.5, yc + 10, 11, OWN, WHITE)
        L(S, x + 2, yc + 22.5, t, 11, INK, True, "c", cw - 4)
    L(S, X0, yc + 35.5, "대수선 = 기둥·보·내력벽·주계단 등 주요 구조부를 고치는 공사", 11, GRAY, True, w=W)


# ═════ 2쪽: 기준일 + 50% ═════
def p2():
    S = page(2, "언제부터, 얼마나 집이었나요?", "확인 1 · 2  날짜와 비율")
    y = 46
    card(S, X0, y, W, 40, tint(DATE, .82), r=0.1)
    badge(S, "calendar-check", X0 + 7, y + 8, 24, DATE, WHITE)
    L(S, X0 + 38, y + 4, "기준일", 13, "7A4E0C", True)
    HL(S, X0 + 38, y + 10, "2023년 12월 31일", 30, INK, w=138)
    L(S, X0 + 38, y + 28, "이날 이미 **사실상 완공**된 **주거용 건축물**이 대상", 13.5, INK, w=138)
    # 가게 → 집 + 시간축
    y = 92
    L(S, X0, y, "근린생활시설(가게·사무실 등)로 허가받고 주택으로 썼다면 **2023.12.31. 이전부터** 사용했어야", 13, NAVY, w=W)
    yc = y + 10
    for i, (ic, c, lab) in enumerate([("storefront", OTH, "허가: 근린생활"), ("bed", RES, "실제: 주택")]):
        x = X0 + i * 50
        card(S, x, yc, 40, 30, tint(c, .78), r=0.12)
        icon(S, ic, x + 12, yc + 2, 16, c)
        L(S, x, yc + 19.5, lab, 13, INK, True, "c", 40)
    shape(S, MSO_SHAPE.RIGHT_ARROW, X0 + 41.5, yc + 11, 7, 8, GRAY)
    bx = X0 + 100; dx = X0 + 155; ty = yc + 13
    rect(S, bx, ty, dx - bx, 6, tint(RES, .55)); rect(S, dx, ty, X0 + W - dx, 6, "DDE1E6")
    line(S, X0 + 91, ty + 3, X0 + 113, ty + 3, RES, 2, end="triangle")
    oval(S, X0 + 114, ty - 1.5, 9, 9, RES, WHITE, lw=2)
    line(S, dx, ty - 5, dx, ty + 9, DATE, 3)
    L(S, bx, ty - 8, "기준일 이전", 12, RES, True)
    L(S, dx + 3, ty - 8, "이후", 12, GRAY, True)
    L(S, bx, ty + 9, "주택 사용 시작(예시)", 11, RES, True, w=52)
    pill(S, dx - 17, ty + 10, "2023.12.31.", 12, DATE, WHITE, w=34)

    # 50%
    y = 140
    card(S, X0, y, W, 34, tint(RES, .82), r=0.1)
    HL(S, X0 + 7, y + 4, "50% 이상", 38, RES, w=76)
    L(S, X0 + 90, y + 4, "건물 전체 **연면적** 중\n**주거용**이 차지하는 비율", 14.5, INK, w=88)
    L(S, X0 + 90, y + 23, "연면적 = 각 층 바닥 넓이의 합", 12, GRAY, True, w=88)
    y = 179
    pill(S, X0, y, "설명용 예시 · 면적 기준 아님", 12, "E3E7EC", INK)
    k = 0.95; bx = X0 + 6; fh = 21; y2f = y + 12; y1f = y2f + fh
    rect(S, bx, y2f, 60 * k, fh, tint(RES, .72), INK, lw=1)
    L(S, bx, y2f, "2층 주택\n**60㎡**", 13, INK, True, "c", 60 * k, fh)
    rect(S, bx, y1f, 60 * k, fh, tint(OTH, .7), INK, lw=1)
    L(S, bx, y1f, "1층 근린생활\n**60㎡**", 13, INK, True, "c", 60 * k, fh)
    cv = rect(S, bx + 60 * k, y1f, 30 * k, fh, tint(RES, .72), INK, lw=1); hatch(cv, "7FC39D", tint(RES, .72))
    L(S, bx + 60 * k, y1f, "주택 사용\n**30㎡**", 12, INK, True, "c", 30 * k, fh)
    line(S, bx - 4, y1f + fh, bx + 90 * k + 4, y1f + fh, INK, 2.5)
    cx = X0 + 106; cwid = W - 106
    L(S, cx, y2f - 2, "전체 연면적", 12.5, GRAY, True)
    HL(S, cx, y2f + 4, "150㎡", 24, INK, w=cwid)
    L(S, cx, y2f + 19, "주거용 (60 + 30)", 12.5, RES, True)
    HL(S, cx, y2f + 25, "90㎡ = 60%", 24, RES, w=cwid)
    by = y1f + fh + 8; kk = W / 150
    rect(S, X0, by, 60 * kk, 12, tint(RES, .72), INK, lw=1)
    b2 = rect(S, X0 + 60 * kk, by, 30 * kk, 12, tint(RES, .72), INK, lw=1); hatch(b2, "7FC39D", tint(RES, .72))
    rect(S, X0 + 90 * kk, by, 60 * kk, 12, tint(OTH, .7), INK, lw=1)
    L(S, X0, by, "주택 60", 13, INK, True, "c", 60 * kk, 12)
    L(S, X0 + 60 * kk, by, "주택 사용 30", 12.5, INK, True, "c", 30 * kk, 12)
    L(S, X0 + 90 * kk, by, "근린생활 60 (주거 아님)", 13, INK, True, "c", 60 * kk, 12)
    mx = X0 + W / 2
    line(S, mx, by - 4, mx, by + 16, WARN, 2.5, dash=DASH.DASH)
    L(S, mx + 2, by + 12.5, "50% 선", 11.5, WARN, True)
    y = by + 20
    for i, t in enumerate(["근린생활시설을 **주택으로 쓰는 부분**도 주거용 면적에 넣어요", "**층 수가 아니라 연면적 비율**로 따져요"]):
        icon(S, "check-circle", X0, y + i * 10, 8, RES)
        L(S, X0 + 11, y + i * 10, t, 13.5, INK, w=W - 11, h=8)


# ═════ 3쪽: 집 크기 + 법 제6조 ═════
def p3():
    S = page(3, "집 크기는 기준 이하인가요?", "확인 3  면적")
    cards = [("house", "단독·다중주택", "165㎡", "연면적", "건물 전체 넓이"),
             ("buildings", "다가구주택", "660㎡", "연면적", "건물 전체 넓이"),
             ("building-apartment", "다세대주택", "85㎡", "세대당 전용면적", "공용부분을 뺀 한 세대 넓이")]
    cw = (W - 8) / 3; y = 46
    for i, (ic, nm, num, what, sub) in enumerate(cards):
        x = X0 + i * (cw + 4)
        card(S, x, y, cw, 78, WHITE, LINE, r=0.07, lw=1.5)
        badge(S, ic, x + cw / 2 - 10, y + 5, 20, RES)
        L(S, x, y + 27, nm, 14.5, INK, True, "c", cw)
        HL(S, x + 2, y + 35, num, 34, NAVY, "c", cw - 4)
        L(S, x, y + 51, "이하", 14, NAVY, True, "c", cw)
        pill(S, x + 4, y + 59, what, 12, tint(NAVY, .88), NAVY, w=cw - 8)
        L(S, x + 2, y + 69.5, sub, 11.5, GRAY, True, "c", cw - 4)
    L(S, X0, 127, "근린생활시설로 허가받고 주택으로 쓰는 건물도 **위 기준을 똑같이** 적용해요", 12.5, INK, w=W)
    # 위반면적 포함
    y = 137
    pic(S, CV / "architect_tape.png", X0 + 2, y + 2, h=34)
    xa = X0 + 36
    L(S, xa, y + 1, "위반면적도 더해서 재요", 17, NAVY, True, w=W - 36)
    yb = y + 14; h = 18
    rrect(S, xa, yb, 40, h, tint(RES, .75), None, r=0.2)
    L(S, xa, yb, "허가받은\n부분", 13, INK, True, "c", 40, h)
    L(S, xa + 40, yb, "+", 24, NAVY, True, "c", 10, h)
    w2 = rrect(S, xa + 50, yb, 40, h, WHITE, WARN, r=0.2, lw=2, dash=DASH.DASH); hatch(w2, "F6CFCB", WHITE)
    L(S, xa + 50, yb, "위반\n부분", 13, INK, True, "c", 40, h)
    L(S, xa + 90, yb, "=", 24, NAVY, True, "c", 10, h)
    rrect(S, xa + 100, yb, 46, h, NAVY, None, r=0.2)
    L(S, xa + 100, yb, "합친 넓이로\n기준과 비교", 13, WHITE, True, "c", 46, h)
    # 165~330
    y = 182
    card(S, X0, y, W, 60, PAPER)
    L(S, X0 + 6, y + 4, "단독·다중주택이 165㎡를 넘는다면?", 15, NAVY, True, w=W - 12)
    bx = X0 + 6; bw = W - 12; by = y + 15
    rect(S, bx, by, bw / 2, 14, tint(NAVY, .8))
    L(S, bx, by, "165㎡ 이하", 14, NAVY, True, "c", bw / 2, 14)
    r2 = rect(S, bx + bw / 2, by, bw / 2, 14, WHITE, GRAY, lw=1.5, dash=DASH.DASH); hatch(r2, "D3D9E0", WHITE)
    L(S, bx + bw / 2, by, "165㎡ 초과 ~ 330㎡ 이하", 13.5, INK, True, "c", bw / 2, 14)
    line(S, bx + bw * .75, by + 15, bx + bw * .75, by + 22, INK, 2, end="triangle")
    L(S, bx, by + 20, "기준 범위", 13, NAVY, True, "c", bw / 2)
    rrect(S, bx + bw / 2 - 16, by + 23.5, bw / 2 + 16, 18, tint(DATE, .78), None, r=0.2)
    L(S, bx + bw / 2 - 16, by + 23.5, "**조례로 정할 범위**예요\n건축과에 꼭 확인하세요", 13, INK, False, "c", bw / 2 + 16, 18)
    # 법 제6조
    y = 246
    card(S, X0, y, W, 43, tint(OWN, .9))
    L(S, X0 + 6, y + 3.5, "그 밖에 **법 제6조 각 호 기준**에 모두 맞아야 해요", 14, NAVY, w=W - 12)
    reqs = [("key", "대지 사용권리"), ("road-horizon", "도로"), ("shield-check", "구조안전·방화"), ("fire-extinguisher", "소방·피난"), ("receipt", "체납 없음")]
    cw = (W - 12) / 5
    for i, (ic, t) in enumerate(reqs):
        x = X0 + 6 + i * cw
        badge(S, ic, x + cw / 2 - 7, y + 14, 14, NAVY, WHITE)
        L(S, x, y + 31, t, 13, INK, True, "c", cw)


# ═════ 4쪽: 제외 + 과태료 ═════
def p4():
    S = page(4, "이런 경우는 제외돼요", "확인 4  제외 · 과태료")

    def head(y, ic, t):
        badge(S, ic, X0, y, 14, WARN)
        L(S, X0 + 18, y, t, 17, INK, True, h=14)

    y = 46
    head(y, "map-trifold", "가. 건물이 이런 곳에 있으면")
    chips = ["도시·군계획시설 부지(도로·공원 등)", "개발제한구역", "도시개발구역", "정비구역", "보전산지 등"]
    x, yy = X0 + 18, y + 18
    for t in chips:
        w = width(t, 12.5, True) + 7
        if x + w > X0 + 126:
            x, yy = X0 + 18, yy + 11
        pill(S, x, yy, t, 12.5, tint(WARN, .86), INK, w=w); x += w + 3
    line(S, X0 + 128, y + 34, X0 + 136, y + 34, INK, 2.5, end="triangle")
    excl(S, X0 + 139, y + 29.5, "원칙적 제외", 14)
    L(S, X0 + 18, y + 53, "법 제3조제2항 예외는 **실제 건물 주소**로 확인", 13, INK, w=W - 18)

    y = 116
    line(S, X0, y - 5, X0 + W, y - 5, LINE, 1)
    head(y, "seal-check", "나. 예전에 양성화 승인을 받았고")
    yb = y + 18; h = 22
    rrect(S, X0 + 18, yb, 58, h, tint(NAVY, .88), None, r=0.15)
    L(S, X0 + 18, yb, "옛 양성화 특별조치법\n으로 **사용승인**", 12.5, INK, False, "c", 58, h)
    oval(S, X0 + 79, yb + 5, 12, 12, NAVY)
    L(S, X0 + 79, yb + 5, "+", 20, WHITE, True, "c", 12, 12)
    rrect(S, X0 + 94, yb, 40, h, tint(NAVY, .88), None, r=0.15)
    L(S, X0 + 94, yb, "그 뒤 **소유권**\n**변동 없음**", 12.5, INK, False, "c", 40, h)
    line(S, X0 + 137, yb + 11, X0 + 145, yb + 11, INK, 2.5, end="triangle")
    excl(S, X0 + 148, yb + 6.5, "제외", 15)
    poly(S, [(X0 + 18, yb + h + 2), (X0 + 18, yb + h + 4.5), (X0 + 134, yb + h + 4.5), (X0 + 134, yb + h + 2)], None, NAVY, lw=1.75, close=False)
    L(S, X0 + 18, yb + h + 6, "**두 가지 모두** 해당할 때 · 2026.12.17. 전에 폐지된 법 기준", 13, NAVY, w=160)

    y = 180
    line(S, X0, y - 5, X0 + W, y - 5, LINE, 1)
    head(y, "receipt", "다. 과태료·이행강제금 체납")
    yb = y + 18
    rrect(S, X0 + 18, yb, 58, 13, tint(NAVY, .88), None, r=0.25)
    L(S, X0 + 18, yb, "**소유자**가 체납 중", 13, INK, False, "c", 58, 13)
    line(S, X0 + 79, yb + 6.5, X0 + 87, yb + 6.5, INK, 2.5, end="triangle")
    excl(S, X0 + 90, yb + 2, "원칙적 제외", 14)
    path(S, [(X0 + 28, yb + 13), (X0 + 28, yb + 22.5), (X0 + 35, yb + 22.5)], DATE, 2, end="triangle")
    rrect(S, X0 + 37, yb + 16, W - 37, 13, tint(DATE, .78), None, r=0.3)
    L(S, X0 + 37, yb + 16, "**예외** · 1년 안에 모두 납부하는 조건이면 사용승인 가능", 12.5, INK, False, "c", W - 37, 13)

    y = 236
    card(S, X0, y, W, 48, PAPER)
    badge(S, "coins", X0 + 6, y + 6, 18, GOV, WHITE)
    L(S, X0 + 29, y + 4, "과태료는 얼마?", 13.5, GOV, True)
    HL(S, X0 + 29, y + 11, "이행강제금 5회분 상당", 21, INK, w=115)
    L(S, X0 + 29, y + 25, "· 5회 미만 부과받았다면 **이미 낸 이행강제금은 차감**", 12.5, INK, w=148)
    L(S, X0 + 29, y + 34, "· 부과 이력·추가 위반 여부에 따라 달라져요", 12.5, INK, w=148)


# ═════ 5쪽: 3컷 + 서류 ═════
def p5():
    S = page(5, "무엇을 찾고, 누구에게 맡기나요?", "준비 서류", 26)
    pw = (W - 6) / 3; ph = pw / 1.45; y = 60
    lines = [("먼저 상담부터!", 0.3), ("서류 작성을 의뢰해요", 0.3), ("구청에 신고합니다", 0.4)]
    caps = ["지원상담센터에서 상담", "건축사에게 직접 의뢰", "소유자가 구청에 신고"]
    for i, (img, (t, tip)) in enumerate(zip(("p5_c1_crop", "p5_c2_crop", "p5_c3_crop"), lines)):
        x = X0 + i * (pw + 3)
        panel(S, CM / f"{img}.png", x, y, pw, ph); dot(S, x + 2, y + 2, i + 1, 7)
        L(S, x, y + ph + 1.5, caps[i], 12, NAVY, True, "c", pw)
        sz = fit(t, 12.5, pw - 12, True)
        w = width(t, sz, True) + 8
        say(S, x + (pw - w) / 2, y - 15, t, (x + pw * tip, y + 6), sz, w=w)
    y = 111; cw = (W - 8) / 2; rx = X0 + cw + 8
    for x, c, t in ((X0, OWN, "내가 찾는 옛 자료 (예시)"), (rx, ARC, "건축사가 만드는 서류")):
        rrect(S, x, y, cw, 11, c, None, r=0.4); L(S, x, y, t, 14.5, WHITE, True, "c", cw, 11)
    L(S, X0, y + 13.5, "**2023.12.31. 이전 사실상 완공** 확인 서류", 12, INK, w=cw)
    left = [("receipt", "재산세 등 세금·수도·전기 고지서"), ("airplane-tilt", "항공측량사진 등 공공기관 자료"),
            ("signature", "당시 시공사와 쓴 계약서"), ("image", "공사 사진"), ("coins", "공사대금 완납 영수증")]
    for i, (ic, t) in enumerate(left):
        yy = y + 23 + i * 13
        badge(S, ic, X0, yy, 11, OWN); L(S, X0 + 14, yy, t, 13, INK, True, w=cw - 14, h=11)
    yn = y + 90
    card(S, X0, yn, cw, 17, tint(OWN, .88), r=0.15)
    L(S, X0 + 3, yn, "위는 예시예요. 보유 자료를 가지고\n먼저 **상담**받으세요", 12, INK, False, "l", cw - 6, 17)
    L(S, rx, y + 13.5, "소유자가 건축사에게 **작성 의뢰**", 12, INK, w=cw)
    right = [("blueprint", "설계도서", "건축사가 작성"), ("file-text", "특정건축물신고서", "시행령 서식 1"),
             ("clipboard-text", "특정건축물 현장조사서", "시행령 서식 2")]
    for i, (ic, t, sub) in enumerate(right):
        yy = y + 23 + i * 15
        badge(S, ic, rx, yy, 12, ARC)
        L(S, rx + 15, yy - 0.5, t, 13, INK, True, w=cw - 15); L(S, rx + 15, yy + 6, sub, 11, GRAY, True, w=cw - 15)
    yh = y + 69
    line(S, rx, yh, rx + cw, yh, GRAY, 1, dash=DASH.DASH)
    L(S, rx, yh + 2, "해당할 때만 추가", 12, GRAY, True)
    badge(S, "key", rx, yh + 9, 11, GOV)
    L(S, rx + 14, yh + 8.5, "대지의 소유 또는 사용에 관한\n권리를 증명하는 서류", 11.5, INK, True, w=cw - 14)
    badge(S, "stairs", rx, yh + 23, 11, GOV)
    L(S, rx + 14, yh + 22.5, "집합건물의 공용부분(계단·복도 등)을\n변경했다면 결의를 증명하는 서류", 11.5, INK, True, w=cw - 14)
    yl = y + 109
    L(S, X0, yl, "결의 근거: 「집합건물의 소유 및 관리에 관한 법률」 제15조제1항", 11, GRAY, True, w=W)
    # 묶음 → 신고
    yb = yl + 8
    path(S, [(X0 + cw / 2, yb), (X0 + cw / 2, yb + 4), (rx + cw / 2, yb + 4), (rx + cw / 2, yb)], GRAY, 2)
    line(S, X0 + 44, yb + 4, X0 + 44, yb + 11, GRAY, 2, end="triangle")
    card(S, X0, yb + 12, W, 34, tint(NAVY, .92), r=0.12)
    badge(S, "folder-simple", X0 + 32, yb + 17, 24, NAVY, WHITE)
    HL(S, X0 + 60, yb + 12, "신고서류 묶음", 19, NAVY, w=52, h=34)
    line(S, X0 + 114, yb + 29, X0 + 126, yb + 29, INK, 2.5, end="triangle")
    badge(S, "bank", X0 + 129, yb + 19, 20, GOV, WHITE)
    L(S, X0 + 152, yb + 12, "소유자가\n**구청에 신고**", 13, INK, False, "l", 28, 34)


# ═════ 6쪽: 절차 · 상담 ═════
def p6():
    S = page(6, "이렇게 진행돼요", "신고 절차 · 상담")
    steps = [("handshake", "서류 작성\n의뢰", "소유자 →\n건축사", ARC), ("folder-simple", "양성화\n신고", "소유자 →\n구청", OWN),
             ("users-three", "건축위원회\n심의", "구청\n건축과", GOV), ("receipt", "과태료\n부과", "구청 →\n소유자", GOV),
             ("currency-krw", "과태료\n납부", "소유자 →\n구청", OWN), ("seal-check", "사용승인서\n교부", "구청 →\n소유자", GOV)]
    y = 46; sw = (W - 5 * 2.5) / 6
    for i, (ic, t, who, c) in enumerate(steps):
        x = X0 + i * (sw + 2.5)
        card(S, x, y, sw, 52, tint(c, .88), r=0.12)
        dot(S, x + 1.5, y + 1.5, i + 1, 7, c)
        badge(S, ic, x + sw / 2 - 6, y + 7, 12, c, WHITE)
        L(S, x + 1, y + 21.5, t, 12, INK, True, "c", sw - 2)
        L(S, x + 1, y + 34.5, who, 11, GRAY, True, "c", sw - 2)
        if i < 5:
            shape(S, MSO_SHAPE.CHEVRON, x + sw + 0.3, y + 22, 2, 6, "9AA3AF")
    x6 = X0 + 5 * (sw + 2.5) + sw / 2
    line(S, x6, y + 52, x6, y + 56, DATE, 2.5)
    rrect(S, X0 + 62, y + 56, W - 62, 14, tint(DATE, .78), None, r=0.3)
    L(S, X0 + 62, y + 56, "**기준에 맞으면**, 신고받은 날부터 **30일 이내** 교부", 13, INK, False, "c", W - 62, 14)
    L(S, X0, y + 56, "과태료 기준은 4쪽", 11.5, GRAY, True, "l", 58, 14)
    # 신고 기간(한 줄)
    y = 119
    L(S, X0, y, "신고 기간  **2026.12.17. ~ 2028.6.16.** (18개월)", 14, "7A4E0C", w=W)
    # 상담
    y = 131
    badge(S, "phone", X0, y, 11, NAVY)
    L(S, X0 + 14, y, "상담 · 문의", 17, NAVY, True, h=11)
    card(S, X0, y + 14, W, 37, PAPER)
    rows = [("buildings", "**동작구 건축사 특정건축물 지원상담센터** · 동작구청 건축과"),
            ("map-pin", "**장승배기로 70, 8층**"), ("clock", "매주 **월~금 오후 2시~5시** · **선착순** 상담")]
    for i, (ic, t) in enumerate(rows):
        yy = y + 17.5 + i * 11
        badge(S, ic, X0 + 4, yy, 9, NAVY, WHITE); L(S, X0 + 17, yy, t, 13, INK, w=W - 21, h=9)
    # 전화표
    y = 187
    L(S, X0, y, "**건물이 있는 동**의 담당 전화", 13.5, NAVY)
    data = [("노량진1동", "02-820-9004"), ("노량진2동", "02-820-9003"), ("상도1동, 상도2동", "02-820-9009"),
            ("상도3동", "02-820-9010"), ("상도4동", "02-820-9012"), ("대방동", "02-820-9011"),
            ("신대방1동", "02-820-9006"), ("신대방2동", "02-820-9005"), ("사당1동, 흑석동", "02-820-9014"),
            ("사당2동, 사당3동, 동작동", "02-820-9017"), ("사당4동, 사당5동", "02-820-9015"), ("", "")]
    nrow = 6; rh = 8
    tbl = S.add_table(nrow + 1, 4, Mm(X0), Mm(y + 8), Mm(W), Mm(rh * (nrow + 1))).table
    for j, w in enumerate([56, 35, 56, 35]):
        tbl.columns[j].width = Mm(w)
    for r_ in range(nrow + 1):
        tbl.rows[r_].height = Mm(rh)

    def cell(c, v, size, color, bold, align, fill):
        c.margin_top = c.margin_bottom = Mm(0.3)
        c.fill.solid(); c.fill.fore_color.rgb = rgb(fill)
        kit.fill_tf(c.text_frame, v, size, color, bold, align, "m", margin=(1.5, 0.2), spacing=1.0)

    for j, h in enumerate(["담당 동", "전화번호", "담당 동", "전화번호"]):
        cell(tbl.cell(0, j), h, 12, WHITE, True, "c", NAVY)
    for i, (dong, tel) in enumerate(data):
        r_, cb = i % nrow + 1, (i // nrow) * 2
        bg = WHITE if r_ % 2 else "E6EAF0"
        cell(tbl.cell(r_, cb), dong, 12, INK, True, "l", bg)
        cell(tbl.cell(r_, cb + 1), tel, 13, INK, True, "c", bg)
    # 마무리
    y = 259
    rrect(S, X0, y, W, 9.5, tint(WARN, .86), None, r=0.3)
    icon(S, "warning-circle", X0 + 3, y + 1.2, 7, WARN)
    L(S, X0 + 12, y, "**이 안내만으로 양성화가 확정·보장되지는 않습니다.**", 12.5, INK, w=W - 14, h=9.5)
    L(S, X0, y + 11.5, "· 신청서류와 관계 법령 검토 및 심의를 거쳐 최종 결정합니다.\n"
                       "· 자세한 내용은 **동작구청 홈페이지**에서 확인하세요.\n"
                       "· 근거: 「특정건축물 정리에 관한 특별조치법」 및 시행령", 11, INK, w=W)
    L(S, X0, y + 27, "2026년 12월 · **서울특별시 동작구청장**", 12, NAVY, False, "r", W - 2)

kit.EXACT = True
for f in (p1, p2, p3, p4, p5, p6):
    f()
fn = OUT / f"동작구_양성화_카툰_6쪽_{VER}.pptx"
prs.save(fn)
print(fn)
