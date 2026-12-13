"""특정건축물 양성화 A4 5쪽 홍보물 (v5)
- 1쪽·5쪽: 3컷 만화(캔바 그림 + PPT 말풍선 글자)
- 2~4쪽: 조건·서류를 아이콘 배지와 도식으로
- 글꼴: SUIT(본문) / SUIT ExtraBold(제목·큰 숫자)
실행: python3 src/build5.py v5 → out/동작구_양성화_카툰_5쪽_v5.pptx
"""
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Mm, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE_DASH_STYLE as DASH

sys.path.insert(0, str(Path(__file__).parent))
import kit
kit.FONT = "SUIT"
from kit import *  # noqa

HF = "SUIT ExtraBold"          # 제목·큰 숫자용
ROOT = Path(__file__).resolve().parent.parent
CM = ROOT / "assets" / "comic"
CV = ROOT / "assets" / "canva"
OUT = ROOT / "out"; OUT.mkdir(exist_ok=True)
VER = sys.argv[1] if len(sys.argv) > 1 else "v5"

# 색 다듬기(의미는 그대로)
NAVY, INK, GRAY, LINE, PAPER = "1B2F4B", "2B2F36", "6B7280", "D9DEE5", "F5F7FA"
X0, W = 14, 182                 # 좌우 여백 14mm

prs = Presentation()
prs.slide_width, prs.slide_height = Mm(210), Mm(297)


def T(S, x, y, w, h, t, size=13, color=INK, bold=False, align="l", anchor="t", spacing=1.12, **k):
    return text(S, x, y, w, h, t, size, color, bold, align, anchor, spacing=spacing, **k)


def H(S, x, y, w, h, t, size=18, color=NAVY, align="l", anchor="t", acc=None):
    """제목: SUIT ExtraBold. ^^강조^^는 acc 색."""
    return text(S, x, y, w, h, t, size, color, False, align, anchor, acc=acc, spacing=1.05, font=HF)


def page(n, title, kicker):
    s = prs.slides.add_slide(prs.slide_layouts[6]); S = s.shapes
    rect(S, 0, 0, 210, 4, NAVY)
    T(S, X0, 9, 120, 6, "동작구 특정건축물 양성화 안내", 10.5, GRAY, True)
    T(S, 156, 9, 40, 6, f"{n} / 5", 10.5, GRAY, True, "r")
    if kicker:
        box(S, X0, 16.5, len(kicker) * 3.6 + 6, 6.5, kicker, tint(OWN, .82), None, size=11, bold=True, color=OWN, r=0.5)
    H(S, X0, 24 if kicker else 16, W, 14, title, 24)
    return s, S


def sec(S, y, t, color=NAVY, icon_name=None):
    """섹션 제목: 아이콘 배지 + ExtraBold 글자"""
    if icon_name:
        badge(S, icon_name, X0, y, 9, color)
        H(S, X0 + 11.5, y + 0.6, W - 12, 9, t, 16, color, anchor="m")
    else:
        H(S, X0, y, W, 9, t, 16, color, anchor="m")


def panel(S, img, x, y, w, h):
    """만화 칸: 그림 + 테두리"""
    pic(S, img, x, y, w=w, h=h)
    rect(S, x, y, w, h, None, INK, lw=1.75)


def say(S, x, y, w, h, t, tip, size=12.5):
    return bubble(S, x, y, w, h, t, tip, size=size, fill=WHITE, line_c=INK)


def footer_note(S, y, t):
    T(S, X0, y, W, 6, t, 10.5, GRAY)


# ═══════════════ 1쪽 — 3컷: 우리 집도 될까? ═══════════════
def p1():
    s, S = page(1, "우리 집도 양성화 신청할 수 있을까?", None)
    T(S, X0, 31, W, 7, "**양성화** — 기준에 맞는 위반건축물을 한시적으로 **신고·심사**해 적법하게 **사용승인**받도록 하는 제도",
      12.5, INK)
    # 1컷 (크게)
    y1 = 40
    panel(S, CM / "p1_c1_wide.png", X0, y1, W, W / 1.65)
    say(S, X0 + 62, y1 + 3, 56, 14, "허가 없이 지은 옥상방,\n이것도 신고할 수 있을까?", (X0 + 30, y1 + 46))
    say(S, X0 + 78, y1 + 25, 50, 14, "가게로 허가받은 1층에서\n살고 있는데…", (X0 + 134, y1 + 56))
    numdot(S, X0 + 2.5, y1 + 2.5, 7, 1, NAVY, 11)
    # 2·3컷
    y2 = y1 + W / 1.65 + 3
    pw = (W - 3) / 2; ph = pw * 0.75
    panel(S, CM / "p1_c2.png", X0, y2, pw, ph)
    say(S, X0 + 3, y2 + 2.5, 60, 14, "언제부터, 얼마나 주거용으로\n썼는지부터 확인해요!", (X0 + 70, y2 + 26), size=12)
    numdot(S, X0 + pw - 9.5, y2 + 2.5, 7, 2, NAVY, 11)
    panel(S, CM / "p1_c3.png", X0 + pw + 3, y2, pw, ph)
    say(S, X0 + pw + 30, y2 + 2.5, 56, 12, "신고 기간 안에\n꼭 신고해야겠네!", (X0 + pw + 55, y2 + 22), size=12)
    numdot(S, X0 + pw + 5.5, y2 + 2.5, 7, 3, NAVY, 11)

    # 신고 기간 띠
    yb = y2 + ph + 5
    rrect(S, X0, yb, W, 22, tint(DATE, .82), None, r=0.18)
    badge(S, "calendar-dots", X0 + 4, yb + 4, 14, DATE, WHITE)
    T(S, X0 + 21, yb + 3, 40, 6, "신고 기간", 12, "8A5A12", True)
    H(S, X0 + 21, yb + 8.5, 120, 11, "2026. 12. 17. ~ 2028. 6. 16.", 21, INK)
    box(S, X0 + W - 34, yb + 6.5, 29, 9, "18개월", DATE, None, size=15, bold=True, color=WHITE, r=0.5)

    # 확인 대상 4가지
    yc = yb + 26
    H(S, X0, yc, W, 8, "허가·신고나 사용승인 없이 이렇게 된 건물이 대상이에요", 14.5, NAVY)
    items = [("hammer", "허가·신고 없이\n건축"), ("wrench", "대수선\n(크게 고친 경우)"),
             ("storefront", "용도변경\n(가게를 주택으로 등)"), ("file-text", "허가는 받았지만\n사용승인 없음")]
    cw = (W - 9) / 4
    for i, (ic, t) in enumerate(items):
        x = X0 + i * (cw + 3)
        rrect(S, x, yc + 9.5, cw, 30, PAPER, None, r=0.12)
        badge(S, ic, x + cw / 2 - 6.5, yc + 12, 13, OWN, WHITE)
        T(S, x, yc + 26, cw, 12, t, 11.5, INK, True, "c", spacing=1.0)


# ═══════════════ 2쪽 — 언제부터? 얼마나 주거용? ═══════════════
def p2():
    s, S = page(2, "언제부터, 얼마나 주거용으로 썼나요?", "확인 ① · ②")
    # ── ① 기준일 ──
    sec(S, 40, "① 기준일 ^^2023년 12월 31일^^", NAVY, "calendar-check")
    # 같은 공간 전·후 비교 카드 (왼쪽)
    y = 53
    for i, (ic, c, lab, when) in enumerate([("storefront", OTH, "예전: 가게", "근린생활시설로 허가"),
                                             ("bed", RES, "지금: 주택", "생활공간으로 사용")]):
        x = X0 + i * 47
        rrect(S, x, y, 40, 32, tint(c, .8), None, r=0.12)
        icon(S, ic, x + 12, y + 3, 16, c)
        T(S, x, y + 20, 40, 6, f"**{lab}**", 13, INK, align="c")
        T(S, x, y + 26, 40, 5, when, 10.5, GRAY, align="c")
    shape(S, MSO_SHAPE.RIGHT_ARROW, X0 + 41, y + 12, 5, 7, GRAY)
    # 핵심 문장 (오른쪽)
    rx = X0 + 96
    T(S, rx, 52, X0 + W - rx, 34,
      "기준일 당시 **사실상 완공**된 **주거용 건축물**이 대상이에요.\n\n가게(근린생활시설)로 허가받은 곳은 기준일 **이전부터** 주택으로 사용했어야 해요.",
      12.5, INK, spacing=1.12)
    # 시간축: 기준일 이전(초록 구간) / 이후
    ty = 98; dx = 150
    rect(S, X0, ty - 2, dx - X0, 4, tint(RES, .6))
    rect(S, dx, ty - 2, X0 + W - dx, 4, "E3E6EA")
    oval(S, 64 - 3, ty - 3, 6, 6, RES, WHITE, lw=1.5)
    path(S, [(X0 + 67, y + 32), (X0 + 67, ty - 7), (64, ty - 7), (64, ty - 3.5)], RES, 1.5, end="triangle", size="sm")
    T(S, 34, ty + 3, 60, 6, "주택으로 사용 시작 (예시)", 11.5, RES, True, "c")
    line(S, dx, ty - 6, dx, ty + 6, DATE, 2.5)
    box(S, dx - 17, ty + 3.5, 34, 7, "2023. 12. 31.", DATE, None, size=12, bold=True, color=WHITE, r=0.5)
    T(S, X0, ty - 8.5, 30, 5, "기준일 이전", 10.5, RES, True)
    T(S, X0 + W - 30, ty - 8.5, 30, 5, "이후", 10.5, GRAY, True, "r")

    # ── ② 50% ──
    sec(S, 112, "② 건물 전체 연면적의 ^^50% 이상^^이 주거용", NAVY, "house-line")
    y = 126
    box(S, X0, y, 34, 6, "예시 건물 · 예시 수치", "E7EAEE", None, size=10.5, color=INK, bold=True, r=0.5)
    k = 0.52; bx = X0 + 2; y2f = y + 9; y1f = y2f + 15; fh = 15
    rect(S, bx, y2f, 80 * k, fh, tint(RES, .78), WHITE, lw=1.5)
    T(S, bx, y2f, 80 * k, fh, "2층 주택\n**80㎡**", 12, INK, align="c", anchor="m", spacing=1.0)
    rect(S, bx, y1f, 70 * k, fh, tint(OTH, .75), WHITE, lw=1.5)
    T(S, bx, y1f, 70 * k, fh, "1층 가게\n**70㎡**", 12, INK, align="c", anchor="m", spacing=1.0)
    cv = rect(S, bx + 70 * k, y1f, 50 * k, fh, tint(RES, .78), WHITE, lw=1.5); hatch(cv, "8CC7A5", tint(RES, .78))
    T(S, bx + 70 * k, y1f, 50 * k, fh, "주택으로 바꾼\n**50㎡**", 12, INK, align="c", anchor="m", spacing=1.0)
    line(S, bx - 2, y1f + fh, bx + 120 * k + 2, y1f + fh, INK, 1.75)
    # 비율 막대
    cx = X0 + 74; bw = W - 74
    T(S, cx, y, bw, 7, "**연면적** = 각 층 바닥 넓이의 합 = 120 + 80 = **200㎡**", 12.5, INK)
    by = y + 15; kk = bw / 200
    rrect(S, cx, by, 130 * kk, 11, tint(RES, .78), None, r=0.0)
    b2 = rect(S, cx + 80 * kk, by, 50 * kk, 11, tint(RES, .78), None); hatch(b2, "8CC7A5", tint(RES, .78))
    rect(S, cx + 130 * kk, by, 70 * kk, 11, tint(OTH, .75), None)
    T(S, cx, by, 80 * kk, 11, "주택 80", 11, INK, True, "c", "m")
    T(S, cx + 80 * kk, by, 50 * kk, 11, "바꾼 50", 11, INK, True, "c", "m")
    T(S, cx + 130 * kk, by, 70 * kk, 11, "가게 70", 11, INK, True, "c", "m")
    mx = cx + bw / 2
    line(S, mx, by - 3.5, mx, by + 14, WARN, 2, dash=DASH.SQUARE_DOT)
    T(S, mx - 12, by - 8.5, 24, 5, "50%", 11, WARN, True, "c")
    H(S, cx, by + 14, bw, 9, "^^주거용 130㎡ = 65%^^ · 50% 이상", 15, INK, acc=RES)
    T(S, X0, 168, W, 13,
      "· 가게를 **주거용으로 바꾼 부분**(빗금)도 주거용 면적에 넣어요.\n· 층 수가 아니라 **바닥 넓이**로 따져요. (예: 2층 80㎡만 주택이면 40%로 50% 미만)",
      12, INK, spacing=1.15)

    # ── 다른 요건 ──
    y = 186
    rrect(S, X0, y, W, 40, PAPER, None, r=0.1)
    H(S, X0 + 5, y + 4, W - 10, 8, "날짜·면적만으로 끝나지 않아요", 15, NAVY)
    T(S, X0 + 5, y + 11.5, W - 10, 6, "**법 제6조의 다른 요건**도 충족해야 해요. 이런 것들을 함께 확인합니다.", 12, INK)
    reqs = [("key", "땅 사용권리"), ("road-horizon", "도로"), ("shield-check", "안전"), ("fire-extinguisher", "소방"), ("receipt", "체납 등")]
    cw = (W - 10) / 5
    for i, (ic, t) in enumerate(reqs):
        x = X0 + 5 + i * cw
        badge(S, ic, x + cw / 2 - 6, y + 19.5, 12, NAVY, WHITE)
        T(S, x, y + 32, cw, 6, t, 12, INK, True, "c")

    # 캐릭터 한 컷: 건축사가 줄자로 잼(크기 기준 예고) 대신 → 하단 안내
    pic(S, CV / "grandpa_photo.png", X0 + 2, 231, h=52)
    say(S, X0 + 28, 236, 78, 15, "우리 옥상방은 2023년 전에\n다 지었으니 확인해 볼 만하겠네", (X0 + 18, 246), size=12)
    rrect(S, X0 + 112, 232, W - 112, 46, tint(OWN, .88), None, r=0.1)
    T(S, X0 + 116, 233, W - 120, 44,
      "**다음 쪽에서**\n③ 집 크기 기준\n④ 원칙적으로 제외되는 경우\n를 확인하세요.",
      12.5, INK, spacing=1.2, anchor="m")


# ═══════════════ 3쪽 — 크기 · 제외 ═══════════════
def p3():
    s, S = page(3, "집 크기와 제외되는 경우", "확인 ③ · ④")
    sec(S, 40, "③ 집 크기 기준 — 유형마다 재는 넓이가 달라요", NAVY, "ruler")
    cards = [("house", "단독·다중주택", "165㎡", "연면적", "건물 전체"),
             ("buildings", "다가구주택", "660㎡", "연면적", "건물 전체"),
             ("building-apartment", "다세대주택", "85㎡", "세대당 전용면적", "한 세대만 쓰는 넓이")]
    cw = (W - 8) / 3
    for i, (ic, nm, num, what, sub) in enumerate(cards):
        x = X0 + i * (cw + 4); y = 53
        rrect(S, x, y, cw, 54, WHITE, LINE, r=0.1, lw=1)
        badge(S, ic, x + cw / 2 - 8, y + 4, 16, RES, None)
        T(S, x, y + 21.5, cw, 6, nm, 13, INK, True, "c")
        H(S, x, y + 27.5, cw, 11, f"{num} 이하", 24, NAVY, "c")
        box(S, x + 8, y + 39.5, cw - 16, 7, f"**{what}**", tint(NAVY, .9), None, size=11.5, color=INK, r=0.5)
        T(S, x, y + 47, cw, 5, sub, 10.5, GRAY, align="c")
    # 위반면적 포함
    y = 111
    pic(S, CV / "architect_tape.png", X0, y - 2, h=32)
    xa = X0 + 26
    H(S, xa, y, 150, 8, "위반면적도 포함해서 재요", 14, NAVY)
    rrect(S, xa, y + 10, 40, 11, tint(RES, .8), None, r=0.2)
    T(S, xa, y + 10, 40, 11, "허가받은 부분", 12, INK, True, "c", "m")
    T(S, xa + 40, y + 10, 8, 11, "+", 18, NAVY, True, "c", "m", font=HF)
    w2 = rrect(S, xa + 48, y + 10, 52, 11, None, WARN, r=0.2, lw=1.5, dash=DASH.DASH); hatch(w2, "F4C4C0", WHITE)
    T(S, xa + 48, y + 10, 52, 11, "위반 부분(허가 없이 늘린 곳)", 11, INK, True, "c", "m")
    T(S, xa + 100, y + 10, 8, 11, "=", 18, NAVY, True, "c", "m", font=HF)
    T(S, xa + 108, y + 10, 50, 11, "합친 넓이로 비교", 12, INK, True, anchor="m")
    # 165~330
    y = 134
    T(S, xa, y, 156, 6, "단독·다중주택이 165㎡를 넘으면?", 12, INK, True)
    kx = 92 / 330
    rrect(S, xa, y + 7, 165 * kx, 8, tint(NAVY, .85), None, r=0.0)
    T(S, xa, y + 7, 165 * kx, 8, "165㎡ 이하", 11, NAVY, True, "c", "m")
    r2 = rect(S, xa + 165 * kx, y + 7, 165 * kx, 8, None, GRAY, lw=1, dash=DASH.DASH); hatch(r2, "DCE1E7", WHITE)
    T(S, xa + 165 * kx, y + 7, 165 * kx, 8, "165 초과~330 이하", 10.5, INK, True, "c", "m")
    T(S, xa + 96, y + 6, 62, 11, "**조례로 정할 범위**\n건축과 확인 필요", 11.5, INK, anchor="m", spacing=1.05)

    # ── ④ 제외 ──
    sec(S, 156, "④ 이런 경우는 ^^원칙적으로 제외^^", WARN, "warning-circle")

    def tag_x(x, y, t):
        g = group(S, "제외 표시")
        icon(g.shapes, "x-circle", x, y, 7, WARN)
        T(S, x + 8, y - 0.5, 34, 8, t, 13, WARN, True, anchor="m", font=HF)

    # 가. 주소
    y = 167
    badge(S, "map-trifold", X0, y, 13, WARN)
    T(S, X0 + 16, y - 0.5, 40, 7, "가. 이런 곳에 있으면", 13, INK, True)
    chips = ["도시·군계획시설 부지(도로·공원 등)", "개발제한구역", "도시개발구역", "정비구역", "보전산지 등"]
    xs = [X0 + 16, X0 + 79, X0 + 16, X0 + 44, X0 + 66]
    ys = [y + 7, y + 7, y + 15, y + 15, y + 15]
    ws = [61, 30, 26, 20, 24]
    for t, x, yy, w in zip(chips, xs, ys, ws):
        box(S, x, yy, w, 7, t, tint(WARN, .88), None, size=11, r=0.5)
    line(S, X0 + 112, y + 14, X0 + 120, y + 14, INK, 1.75, end="triangle")
    tag_x(X0 + 122, y + 10.5, "원칙적 제외")
    T(S, X0 + 16, y + 23, W - 16, 6, "단, **법 제3조제2항의 예외**에 해당하는지는 **실제 건물 주소**로 확인하세요.", 11.5, INK)

    # 나. 과거 양성화 (그리고)
    y = 199
    badge(S, "seal-check", X0, y, 13, WARN)
    T(S, X0 + 16, y - 0.5, 60, 7, "나. 예전에 양성화 승인", 13, INK, True)
    box(S, X0 + 16, y + 7, 66, 15, "2026.12.17 전에 폐지된\n**양성화 특별조치법**으로 **사용승인**", tint(NAVY, .9), None, size=11.5, r=0.15)
    oval(S, X0 + 84, y + 10, 9, 9, NAVY)
    T(S, X0 + 84, y + 10, 9, 9, "+", 15, WHITE, True, "c", "m", font=HF)
    T(S, X0 + 80, y + 19.5, 17, 5, "그리고", 10.5, NAVY, True, "c")
    box(S, X0 + 95, y + 7, 30, 15, "그 뒤\n**소유권 변동 없음**", tint(NAVY, .9), None, size=11.5, r=0.15)
    poly(S, [(X0 + 16, y + 24), (X0 + 16, y + 26), (X0 + 125, y + 26), (X0 + 125, y + 24)], None, NAVY, lw=1.5, close=False)
    T(S, X0 + 16, y + 26.5, 109, 5, "두 조건에 **모두** 해당할 때", 11, NAVY, align="c")
    line(S, X0 + 127, y + 14.5, X0 + 133, y + 14.5, INK, 1.75, end="triangle")
    tag_x(X0 + 135, y + 11, "제외")

    # 다. 체납 (원칙→예외)
    y = 234
    badge(S, "receipt", X0, y, 13, WARN)
    T(S, X0 + 16, y - 0.5, 60, 7, "다. 체납이 있으면", 13, INK, True)
    box(S, X0 + 16, y + 7, 66, 10, "**소유자**의 과태료·이행강제금 체납", tint(NAVY, .9), None, size=11.5, r=0.3)
    line(S, X0 + 84, y + 12, X0 + 92, y + 12, INK, 1.75, end="triangle")
    tag_x(X0 + 94, y + 8.5, "원칙적 제외")
    path(S, [(X0 + 49, y + 17), (X0 + 49, y + 23), (X0 + 56, y + 23)], DATE, 1.5, end="triangle", size="sm")
    box(S, X0 + 57, y + 19, W - 57, 9, "**단, 예외** · 1년 안에 모두 납부하는 조건으로 사용승인 가능", tint(DATE, .85), None, size=11.5, r=0.4)

    pic(S, CV / "grandpa_bill.png", X0 + W - 22, 171, h=26)
    footer_note(S, 278, "※ 그림의 건물·수치는 이해를 돕기 위한 예시입니다.")


# ═══════════════ 4쪽 — 서류 ═══════════════
def p4():
    s, S = page(4, "무엇을 찾고, 누구에게 맡기나요?", "준비 서류")
    T(S, X0, 40, W, 7, "주민이 찾는 옛 자료 + 건축사가 작성하는 서류 = **하나의 신고서류 묶음**", 13, INK)
    cw = (W - 6) / 2
    # 왼쪽 열
    lx, rx = X0, X0 + cw + 6
    rrect(S, lx, 50, cw, 9, OWN, None, r=0.4)
    T(S, lx, 50, cw, 9, "소유자가 찾는 옛 자료", 13.5, WHITE, align="c", anchor="m", font=HF)
    rrect(S, rx, 50, cw, 9, ARC, None, r=0.4)
    T(S, rx, 50, cw, 9, "건축사가 작성 (소유자가 의뢰)", 13.5, WHITE, align="c", anchor="m", font=HF)
    T(S, lx, 61, cw, 11, "목적: **2023.12.31 당시\n사실상 완공**됐음을 확인", 12, INK, spacing=1.05)
    pic(S, CV / "grandpa_magnifier.png", lx + cw - 25, 60, h=30)
    items = [("receipt", "재산세 등 세금·수도·전기 고지서"), ("airplane-tilt", "항공측량사진 등\n공공기관 확인 자료"),
             ("signature", "당시 시공사와 쓴 계약서"), ("image", "공사 사진"), ("coins", "공사대금 완납 영수증")]
    y0 = 92
    for i, (ic, t) in enumerate(items):
        y = y0 + i * 13
        badge(S, ic, lx, y, 11, OWN)
        T(S, lx + 13.5, y - 1, cw - 18, 13, t, 12, INK, anchor="m", spacing=1.0)
        line(S, lx + cw - 5, y + 5.5, lx + cw - 1, y + 5.5, OWN, 1.25)
    line(S, lx + cw - 1, y0 + 5.5, lx + cw - 1, 247, OWN, 2)
    rrect(S, lx, 158, cw - 4, 15, tint(OWN, .88), None, r=0.15)
    T(S, lx + 2, 158, cw - 8, 15, "**예시**예요. 전부 낼 필요도, 아무 것 하나면 되는 것도 아니에요. **갖고 있는 자료로 상담**하세요.",
      10.5, INK, anchor="m", spacing=1.05)
    # 오른쪽 열
    pic(S, CV / "architect_drawing.png", rx + cw - 30, 60, h=32)
    docs = [("blueprint", "**설계도서**\n건축사가 작성"), ("file-text", "**특정건축물신고서**\n시행령 서식 1"),
            ("clipboard-text", "**특정건축물 현장조사서**\n시행령 서식 2")]
    for i, (ic, t) in enumerate(docs):
        y = 96 + i * 18
        line(S, rx + 1, y + 7, rx + 5, y + 7, ARC, 1.25)
        badge(S, ic, rx + 6, y + 1, 12, ARC)
        T(S, rx + 20.5, y - 0.5, cw - 22, 15, t, 12, INK, anchor="m", spacing=1.05)
    line(S, rx + 1, 103, rx + 1, 247, ARC, 2)

    # 해당할 때
    y = 176
    H(S, X0 + 4, y, 80, 7, "해당할 때만 추가", 13.5, GRAY)
    rrect(S, X0 + 4, y + 8, cw - 12, 30, WHITE, GRAY, r=0.1, lw=1, dash=DASH.DASH)
    badge(S, "key", X0 + 8, y + 12, 12, NAVY)
    T(S, X0 + 22, y + 9, cw - 31, 28, "**대지(땅)의 소유 또는 사용 권리**를 증명하는 서류", 12, INK, anchor="m", spacing=1.05)
    line(S, X0 + cw - 8, y + 23, lx + cw - 1.5, y + 23, GRAY, 1.25, end="triangle", dash=DASH.DASH, size="sm")
    rrect(S, rx + 6, y + 8, cw - 6, 46, WHITE, GRAY, r=0.08, lw=1, dash=DASH.DASH)
    badge(S, "stairs", rx + 10, y + 12, 12, "9A5B00", tint("E8A33D", .8))
    badge(S, "users-three", rx + 24, y + 12, 12, NAVY)
    icon(S, "gavel", rx + 39, y + 13.5, 9, NAVY)
    T(S, rx + 50, y + 11, cw - 50, 14, "**공용부분**\n계단·복도처럼 함께 쓰는 곳", 11, INK, spacing=1.0, anchor="m")
    T(S, rx + 10, y + 27, cw - 14, 26,
      "변경했다면 **법정 결의**가 있었음을 증명하는 서류 (이웃 한 명 동의로는 부족)\n「집합건물의 소유 및 관리에 관한 법률」\n제15조제1항",
      10.5, INK, spacing=1.05)
    line(S, rx + 6, y + 23, rx + 1.5, y + 23, GRAY, 1.25, end="triangle", dash=DASH.DASH, size="sm")

    # 묶음 → 신고
    y = 236
    line(S, lx + cw - 1, 247, X0 + W / 2 - 11, 247, OWN, 2, end="triangle")
    line(S, rx + 1, 247, X0 + W / 2 + 11, 247, ARC, 2, end="triangle")
    badge(S, "folder-simple", X0 + W / 2 - 11, y, 22, NAVY, tint(NAVY, .85), ratio=0.6)
    H(S, X0 + W / 2 - 40, y + 23, 80, 8, "신고서류 묶음", 15, NAVY, "c")
    line(S, X0 + W / 2 + 12, y + 33, X0 + W / 2 + 30, y + 33, INK, 2, end="triangle")
    badge(S, "bank", X0 + W / 2 + 32, y + 24, 18, NAVY)
    T(S, X0 + W / 2 + 51, y + 26, 40, 14, "소유자가\n**구청에 신고**", 12, INK, anchor="m", spacing=1.0)
    rrect(S, X0, y + 20, 58, 24, PAPER, None, r=0.12)
    T(S, X0 + 3, y + 20, 53, 24, "무엇이 필요한지는\n**지원상담센터**에서\n함께 확인하세요 (5쪽)", 12, INK, anchor="m", spacing=1.1)


# ═══════════════ 5쪽 — 3컷: 상담→의뢰→신고 + 순서·연락처 ═══════════════
def p5():
    s, S = page(5, "상담하고, 맡기고, 신고해요", "신고 절차 · 연락처")
    pw = (W - 6) / 3; ph = pw / 1.45; y = 40
    lines = [("먼저 상담부터\n받아 볼까요?", (0.3, 0.55)), ("이 자료로 도면과\n신고서를 써 주세요", (0.25, 0.5)),
             ("기간 안에\n신고합니다!", (0.45, 0.45))]
    for i, (img, (t, tip)) in enumerate(zip(("p5_c1_crop", "p5_c2_crop", "p5_c3_crop"), lines)):
        x = X0 + i * (pw + 3)
        panel(S, CM / f"{img}.png", x, y, pw, ph)
        numdot(S, x + 2, y + 2, 6, i + 1, NAVY, 10)
        say(S, x + 9, y + 1.5, pw - 11, 10.5, t, (x + pw * tip[0], y + ph * tip[1]), size=10.5)

    # 6단계
    y = 86
    sec(S, y, "처리 순서", NAVY, "arrows-clockwise")
    steps = [("handshake", "서류 작성\n의뢰", "소유자 ▶ 건축사", ARC), ("folder-simple", "양성화\n신고", "소유자 ▶ 구청", OWN),
             ("users-three", "건축위원회\n심의", "구청 건축과", GOV), ("receipt", "과태료\n부과", "구청 ▶ 소유자", GOV),
             ("currency-krw", "과태료\n납부", "소유자 ▶ 구청", OWN), ("seal-check", "사용승인서\n교부", "구청 ▶ 소유자", GOV)]
    sw = (W - 5 * 2.5) / 6; yy = y + 12
    for i, (ic, t, who, c) in enumerate(steps):
        x = X0 + i * (sw + 2.5)
        rrect(S, x, yy, sw, 38, tint(c, .9), None, r=0.12)
        numdot(S, x + 2, yy + 2, 6, i + 1, c, 10)
        badge(S, ic, x + sw / 2 - 6.5, yy + 4, 13, c, WHITE)
        T(S, x, yy + 18, sw, 11, t, 12, INK, True, "c", spacing=1.0)
        T(S, x, yy + 30, sw, 6, who, 9.5, GRAY, True, "c")
        if i < 5:
            shape(S, MSO_SHAPE.CHEVRON, x + sw + 0.3, yy + 15, 2, 5, "AEB6C1")
    # 단계 4·5 과태료, 6 30일
    yn = yy + 40
    x4 = X0 + 3 * (sw + 2.5)
    poly(S, [(x4, yn), (x4, yn + 2), (x4 + 2 * sw + 2.5, yn + 2), (x4 + 2 * sw + 2.5, yn)], None, GOV, lw=1.25, close=False)
    x6 = X0 + 5 * (sw + 2.5)
    poly(S, [(x6, yn), (x6, yn + 2), (x6 + sw, yn + 2), (x6 + sw, yn)], None, DATE, lw=1.25, close=False)
    rrect(S, X0, yn + 4, 118, 19, PAPER, None, r=0.15)
    T(S, X0 + 3, yn + 4, 113, 19,
      "**과태료** = 이행강제금 **5회분** 기준. 이미 낸 이행강제금은 **법에서 정한 경우** 빼고, 부과 이력·추가 위반 여부에 따라 금액이 달라져요.",
      10.5, INK, anchor="m", spacing=1.05)
    rrect(S, X0 + 121, yn + 4, W - 121, 19, tint(DATE, .82), None, r=0.15)
    T(S, X0 + 123, yn + 4, W - 125, 19, "**기준에 맞으면**, 신고받은 날부터 **30일 이내** 교부", 11.5, INK, anchor="m", spacing=1.05)

    # 상담
    y = 163
    sec(S, y, "상담 · 문의", NAVY, "phone")
    info = [("buildings", "**동작구 건축사 특정건축물 지원상담센터**\n동작구청 건축과"),
            ("map-pin", "**장승배기로 70, 8층**"), ("clock", "매주 **월~금 오후 2시~5시**"), ("users", "**선착순** 상담")]
    pos = [(X0, y + 11, 100), (X0 + 104, y + 11, 78), (X0, y + 22, 100), (X0 + 104, y + 22, 78)]
    for (ic, t), (x, yy2, w) in zip(info, pos):
        badge(S, ic, x, yy2, 9, NAVY)
        T(S, x + 11, yy2 - 1.5, w - 11, 12, t, 12, INK, anchor="m", spacing=1.0)

    # 전화표
    y = 196
    T(S, X0, y, W, 6, "**건물이 있는 동**의 담당 전화", 12.5, NAVY)
    data = [("노량진1동", "02-820-9004"), ("노량진2동", "02-820-9003"), ("상도1동, 상도2동", "02-820-9009"),
            ("상도3동", "02-820-9010"), ("상도4동", "02-820-9012"), ("대방동", "02-820-9011"),
            ("신대방1동", "02-820-9006"), ("신대방2동", "02-820-9005"), ("사당1동, 흑석동", "02-820-9014"),
            ("사당2동, 사당3동, 동작동", "02-820-9017"), ("사당4동, 사당5동", "02-820-9015"), ("", "")]
    nrow = 6
    tbl = S.add_table(nrow + 1, 4, Mm(X0), Mm(y + 7), Mm(W), Mm(7 * (nrow + 1))).table
    for j, w in enumerate([56, 35, 56, 35]):
        tbl.columns[j].width = Mm(w)
    for r_ in range(nrow + 1):
        tbl.rows[r_].height = Mm(6.6)
    for j, h in enumerate(["담당 동", "전화번호", "담당 동", "전화번호"]):
        c = tbl.cell(0, j); c.margin_top = c.margin_bottom = Mm(0.4)
        c.fill.solid(); c.fill.fore_color.rgb = rgb(NAVY)
        fill_tf(c.text_frame, h, 11.5, WHITE, True, "c", "m", margin=(1, 0.2))
    for i, (dong, tel) in enumerate(data):
        r_, cb = i % nrow + 1, (i // nrow) * 2
        for j, v in enumerate((dong, tel)):
            c = tbl.cell(r_, cb + j); c.margin_top = c.margin_bottom = Mm(0.4)
            c.fill.solid(); c.fill.fore_color.rgb = rgb(WHITE if r_ % 2 else PAPER)
            fill_tf(c.text_frame, v, 12 if j else 11.5, INK, bool(j), "l" if j == 0 else "c", "m", margin=(1.5, 0.2))

    # 마무리
    y = 258
    rrect(S, X0, y, W, 26, PAPER, None, r=0.1)
    badge(S, "info", X0 + 3, y + 3.5, 9, GRAY, WHITE)
    T(S, X0 + 14, y + 1.5, W - 17, 24,
      "자세한 내용은 **동작구청 홈페이지**에서 확인하세요.\n"
      "이 안내만으로 양성화가 **확정·보장되지는 않습니다.** 신청서류와 관계 법령 검토 및 심의를 거쳐 최종 결정합니다.\n"
      "근거: 「특정건축물 정리에 관한 특별조치법」 및 시행령",
      10.5, INK, spacing=1.12, para_space=1.5)
    T(S, X0, 287, W, 6, "2026년 12월 · **서울특별시 동작구청장**", 11.5, NAVY, align="r")


for f in (p1, p2, p3, p4, p5):
    f()
fn = OUT / f"동작구_양성화_카툰_5쪽_{VER}.pptx"
prs.save(fn)
print(fn)
