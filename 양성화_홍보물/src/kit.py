"""편집 가능한 PPTX 도형·텍스트·픽토그램 공통 도구.
- 모든 글자·수치·화살표·도식은 개별 도형/텍스트로 만든다.
- 픽토그램은 기본 도형을 묶은 그룹이라 PowerPoint에서 색·크기·위치를 바로 고칠 수 있다.
"""
import re
from lxml import etree
from pptx.util import Mm, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE, MSO_PATTERN
from pptx.oxml.ns import qn

FONT = "맑은 고딕"

# ── 색 체계(의미 고정) ─────────────────────────────
INK = "33373D"      # 선·본문
NAVY = "1F3A5F"     # 제목·구조
GRAY = "6B7280"     # 보조 글
LINE = "C9CED6"     # 구분선
PAPER = "F4F6F8"    # 패널 바탕
RES = "2E8B57"      # 주거용 공간 (오직 '주거용' 의미)
RES_L = "D8EFE1"
OTH = "A88E63"      # 다른 용도(가게 등)
OTH_L = "EFE6D6"
WARN = "C8443F"     # 제외·주의 (항상 ✕ 모양과 '제외' 글자 동반)
WARN_L = "FBE5E3"
DATE = "D98A1C"     # 날짜·기한
DATE_L = "FFF1D9"
OWN = "2F6DB5"      # 소유자(주민)·주민 행동
OWN_L = "E3EDF8"
ARC = "6B4FA0"      # 건축사
ARC_L = "ECE6F5"
GOV = "37506B"      # 구청
GOV_L = "E4E9EF"
WHITE = "FFFFFF"
YEL = "F3C44B"

LW = 1.25  # 픽토그램 선 굵기(pt) 통일


def _nostyle(s):
    """테마 스타일(그림자·기본색) 제거 — 색·선은 직접 지정."""
    st = s._element.find(qn("p:style"))
    if st is not None:
        s._element.remove(st)
    s.shadow.inherit = False


def rgb(h):
    return RGBColor.from_string(h)


# ── 기본 도형 ───────────────────────────────────
def shape(sh, kind, x, y, w, h, fill=None, line=None, lw=LW, dash=None, rot=0, adj=None, name=None):
    s = sh.add_shape(kind, Mm(x), Mm(y), Mm(w), Mm(h))
    _nostyle(s)
    if fill:
        s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(lw)
        if dash:
            s.line.dash_style = dash
    else:
        s.line.fill.background()
    if rot:
        s.rotation = rot
    if adj:
        for i, v in enumerate(adj):
            s.adjustments[i] = v
    if name:
        s.name = name
    # 기본 테마 글자색 제거
    s.text_frame.margin_left = s.text_frame.margin_right = Mm(1)
    s.text_frame.margin_top = s.text_frame.margin_bottom = Mm(0.5)
    return s


def rect(sh, x, y, w, h, fill=None, line=None, **k):
    return shape(sh, MSO_SHAPE.RECTANGLE, x, y, w, h, fill, line, **k)


def rrect(sh, x, y, w, h, fill=None, line=None, r=0.15, **k):
    s = shape(sh, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line, **k)
    s.adjustments[0] = r
    return s


def oval(sh, x, y, w, h, fill=None, line=None, **k):
    return shape(sh, MSO_SHAPE.OVAL, x, y, w, h, fill, line, **k)


def hatch(s, fore, back=WHITE, pattern=MSO_PATTERN.WIDE_UPWARD_DIAGONAL):
    s.fill.patterned(); s.fill.pattern = pattern
    s.fill.fore_color.rgb = rgb(fore); s.fill.back_color.rgb = rgb(back)
    return s


def poly(sh, pts, fill=None, line=None, lw=LW, close=True, dash=None):
    """pts: [(x_mm, y_mm), ...]"""
    ff = sh.build_freeform(Mm(pts[0][0]), Mm(pts[0][1]), scale=1.0)
    ff.add_line_segments([(Mm(x), Mm(y)) for x, y in pts[1:]], close=close)
    s = ff.convert_to_shape()
    _nostyle(s)
    if fill:
        s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(lw)
        if dash:
            s.line.dash_style = dash
    else:
        s.line.fill.background()
    return s


def _end(ln, tag, kind="triangle", size="med"):
    el = ln.find(qn(tag))
    if el is None:
        el = etree.SubElement(ln, qn(tag))
    el.set("type", kind); el.set("w", size); el.set("len", size)


def line(sh, x1, y1, x2, y2, color=INK, w=1.5, end=None, start=None, dash=None, size="med"):
    c = sh.add_connector(MSO_CONNECTOR.STRAIGHT, Mm(x1), Mm(y1), Mm(x2), Mm(y2))
    st = c._element.find(qn("p:style"))
    if st is not None:
        c._element.remove(st)
    c.line.color.rgb = rgb(color); c.line.width = Pt(w)
    if dash:
        c.line.dash_style = dash
    ln = c.line._get_or_add_ln()
    if start:
        _end(ln, "a:headEnd", start, size)
    if end:
        _end(ln, "a:tailEnd", end, size)
    return c


def path(sh, pts, color=INK, w=1.5, end=None, dash=None, size="med"):
    """꺾은선 화살표: 각 구간을 선으로, 마지막 구간에만 화살촉."""
    out = []
    for i in range(len(pts) - 1):
        last = i == len(pts) - 2
        out.append(line(sh, *pts[i], *pts[i + 1], color=color, w=w, end=end if last else None, dash=dash, size=size))
    return out


# ── 텍스트 ─────────────────────────────────────
def _font(run, size, bold, color, italic=False, font=None):
    f = run.font
    f.size = Pt(size); f.bold = bold; f.italic = italic
    f.color.rgb = rgb(color)
    rPr = run._r.get_or_add_rPr()
    rPr.set("lang", "ko-KR"); rPr.set("altLang", "en-US")
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", font or FONT)


EXACT = False  # True면 줄간격을 pt 고정값으로(글꼴이 달라도 줄 높이가 같음)
TOKEN = re.compile(r"(\*\*|\^\^)")


def fill_tf(tf, text, size=13, color=INK, bold=False, align="l", anchor="t", acc=None, spacing=1.08,
            margin=(0.6, 0.3), para_space=0, font=None, hfont=None):
    """text: '\n'으로 문단 구분. **굵게**, ^^강조색^^ 지원."""
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = Mm(margin[0])
    tf.margin_top = tf.margin_bottom = Mm(margin[1])
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    al = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
    paras = text.split("\n")
    b, a = bold, False  # 굵게·강조 상태는 줄을 넘어 이어짐
    for i, ptxt in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = al
        p.line_spacing = Pt(round(size * spacing * 1.12, 1)) if EXACT else spacing
        if para_space and i > 0:
            p.space_before = Pt(para_space)
        for part in TOKEN.split(ptxt):
            if part == "**":
                b = not b; continue
            if part == "^^":
                a = not a; continue
            if not part:
                continue
            r = p.add_run(); r.text = part
            # hfont: **굵게** 부분에 쓸 별도 글꼴(예: 제목용 ExtraBold)
            _font(r, size, b and not hfont, (acc or color) if a else color, font=(hfont if (b and hfont) else font))
    return tf


def text(sh, x, y, w, h, t, size=13, color=INK, bold=False, align="l", anchor="t", acc=None, spacing=1.08,
         name=None, para_space=0, margin=(0.6, 0.3), font=None, hfont=None):
    tb = sh.add_textbox(Mm(x), Mm(y), Mm(w), Mm(h))
    fill_tf(tb.text_frame, t, size, color, bold, align, anchor, acc, spacing, margin=margin, para_space=para_space,
            font=font, hfont=hfont)
    if name:
        tb.name = name
    return tb


def label(sh, kind, x, y, w, h, t, fill, line_c=None, size=12, color=INK, bold=False, align="c", anchor="m",
          r=0.2, lw=1.0, acc=None, dash=None):
    s = shape(sh, kind, x, y, w, h, fill, line_c, lw=lw, dash=dash)
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = r
    fill_tf(s.text_frame, t, size, color, bold, align, anchor, acc)
    return s


def box(sh, x, y, w, h, t, fill=WHITE, line_c=None, **k):
    return label(sh, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, t, fill, line_c, **k)


def bubble(sh, x, y, w, h, t, tip, size=13, fill=WHITE, line_c=INK, bold=False, color=INK):
    """말풍선. tip=(x_mm, y_mm) 꼬리 끝 위치."""
    s = shape(sh, MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT, x, y, w, h, fill, line_c, lw=1.25)
    cx, cy = x + w / 2, y + h / 2
    s.adjustments[0] = (tip[0] - cx) / w
    s.adjustments[1] = (tip[1] - cy) / h
    s.adjustments[2] = 0.16667
    fill_tf(s.text_frame, t, size, color, bold, "c", "m", margin=(1.5, 0.8))
    return s


def pic(sh, path_, x, y, h=None, w=None, flip=False):
    p = sh.add_picture(str(path_), Mm(x), Mm(y), height=Mm(h) if h else None, width=Mm(w) if w else None)
    if flip:
        p._element.spPr.find(qn("a:xfrm")).set("flipH", "1")
    return p


def group(sh, name=None):
    g = sh.add_group_shape()
    if name:
        g.name = name
    return g


# ── 기호 ──────────────────────────────────────
def xmark(sh, x, y, s, color=WARN):
    """제외 표시: 빨간 원 + 흰 ✕."""
    g = group(sh, "제외 표시")
    oval(g.shapes, x, y, s, s, color)
    shape(g.shapes, MSO_SHAPE.MATH_MULTIPLY, x + s * 0.12, y + s * 0.12, s * 0.76, s * 0.76, WHITE)
    return g


def check(sh, x, y, s, color=OWN, ring=True):
    g = group(sh, "확인 표시")
    if ring:
        oval(g.shapes, x, y, s, s, color)
        c = WHITE
    else:
        c = color
    poly(g.shapes, [(x + s * .24, y + s * .52), (x + s * .42, y + s * .70), (x + s * .76, y + s * .32)],
         None, c, lw=max(1.5, s * 0.9), close=False)
    return g


def numdot(sh, x, y, s, n, fill=NAVY, size=12):
    o = oval(sh, x, y, s, s, fill)
    fill_tf(o.text_frame, str(n), size, WHITE, True, "c", "m", margin=(0, 0))
    return o


# ── 픽토그램 (s = 한 변 mm) ──────────────────────
def ic_house(sh, x, y, s, fill=WHITE, line_c=INK, door=True, name="집"):
    g = group(sh, name); S = g.shapes
    poly(S, [(x, y + s * .45), (x + s / 2, y + s * .05), (x + s, y + s * .45)], fill, line_c)
    rect(S, x + s * .12, y + s * .45, s * .76, s * .5, fill, line_c)
    if door:
        rect(S, x + s * .42, y + s * .66, s * .18, s * .29, WHITE, line_c)
    return g


def ic_calendar(sh, x, y, s, accent=DATE, mark=True, name="달력"):
    g = group(sh, name); S = g.shapes
    rrect(S, x, y + s * .1, s, s * .88, WHITE, INK, r=0.1)
    rect(S, x, y + s * .1, s, s * .24, accent, INK)
    for rx in (.25, .75):
        rrect(S, x + s * rx - s * .04, y, s * .08, s * .2, INK, None, r=0.5)
    for r_ in range(3):
        for c_ in range(4):
            hit = mark and r_ == 2 and c_ == 3
            rect(S, x + s * (.1 + c_ * .21), y + s * (.42 + r_ * .17), s * .14, s * .11,
                 accent if hit else "D5DAE1", None)
    return g


def ic_doc(sh, x, y, s, fill=WHITE, line_c=INK, lines=3, band=None, name="서류"):
    g = group(sh, name); S = g.shapes
    d = shape(S, MSO_SHAPE.FOLDED_CORNER, x + s * .15, y, s * .7, s, fill, line_c)
    if band:
        rect(S, x + s * .22, y + s * .1, s * .56, s * .16, band)
    for i in range(lines):
        line(S, x + s * .27, y + s * (.38 + i * .15), x + s * .73, y + s * (.38 + i * .15), "9AA3AD", 1.2)
    return g


def ic_bill(sh, x, y, s, name="고지서"):
    return ic_doc(sh, x, y, s, band=WARN, lines=3, name=name)


def ic_key(sh, x, y, s, color=DATE, name="열쇠"):
    g = group(sh, name); S = g.shapes
    oval(S, x, y + s * .3, s * .4, s * .4, color, INK)
    oval(S, x + s * .13, y + s * .43, s * .14, s * .14, WHITE, INK, lw=1)
    rect(S, x + s * .38, y + s * .45, s * .6, s * .1, color, INK)
    rect(S, x + s * .74, y + s * .55, s * .08, s * .15, color, INK)
    rect(S, x + s * .88, y + s * .55, s * .08, s * .12, color, INK)
    return g


def ic_pin(sh, x, y, s, color=WARN, name="위치"):
    g = group(sh, name); S = g.shapes
    poly(S, [(x + s * .18, y + s * .45), (x + s * .5, y + s), (x + s * .82, y + s * .45)], color, None)
    oval(S, x + s * .14, y, s * .72, s * .72, color, None)
    oval(S, x + s * .34, y + s * .2, s * .32, s * .32, WHITE, None)
    return g


def ic_map(sh, x, y, s, name="지도"):
    g = group(sh, name); S = g.shapes
    rect(S, x, y + s * .1, s, s * .8, "F1F3EE", INK)
    rect(S, x + s * .06, y + s * .16, s * .3, s * .3, "CFE3C2", None)  # 공원
    rect(S, x, y + s * .52, s, s * .1, "D5DAE1", None)  # 도로
    rect(S, x + s * .55, y + s * .1, s * .1, s * .8, "D5DAE1", None)
    line(S, x + s * .02, y + s * .57, x + s * .98, y + s * .57, WHITE, 1, dash=MSO_LINE_DASH_STYLE.DASH)
    rect(S, x, y + s * .1, s, s * .8, None, INK)
    ic_pin(S, x + s * .62, y - s * .02, s * .42)
    return g


def ic_photo(sh, x, y, s, aerial=False, name="사진"):
    g = group(sh, name); S = g.shapes
    rect(S, x, y + s * .12, s, s * .76, WHITE, INK)
    rect(S, x + s * .08, y + s * .2, s * .84, s * .6, "DCEBF7" if not aerial else "E6EBDD", None)
    if aerial:
        for (a, b, c_, d) in ((.14, .26, .22, .18), (.42, .26, .14, .22), (.64, .52, .22, .2), (.16, .52, .3, .2)):
            rect(S, x + s * a, y + s * b, s * c_, s * d, "B7C1CC", INK, lw=0.75)
        rect(S, x + s * .08, y + s * .46, s * .84, s * .05, WHITE, None)
    else:
        poly(S, [(x + s * .1, y + s * .78), (x + s * .38, y + s * .42), (x + s * .62, y + s * .78)], "8FB996", None)
        oval(S, x + s * .66, y + s * .26, s * .14, s * .14, YEL, None)
    rect(S, x + s * .08, y + s * .2, s * .84, s * .6, None, INK, lw=0.75)
    return g


def ic_receipt(sh, x, y, s, name="영수증"):
    g = group(sh, name); S = g.shapes
    pts = [(x + s * .2, y), (x + s * .8, y), (x + s * .8, y + s * .9)]
    n = 5
    for i in range(n):
        xr = x + s * .8 - (i + .5) * s * .6 / n
        pts += [(xr, y + s), (xr - s * .3 / n, y + s * .9)]
    pts += [(x + s * .2, y + s * .9)]
    poly(S, pts, WHITE, INK)
    for i in range(2):
        line(S, x + s * .3, y + s * (.18 + i * .14), x + s * .7, y + s * (.18 + i * .14), "9AA3AD", 1.2)
    check(S, x + s * .34, y + s * .48, s * .32, OWN)
    return g


def ic_contract(sh, x, y, s, name="계약서"):
    g = group(sh, name); S = g.shapes
    ic_doc(S, x, y, s, lines=3)
    oval(S, x + s * .52, y + s * .7, s * .2, s * .2, None, WARN, lw=1.5)
    line(S, x + s * .27, y + s * .82, x + s * .48, y + s * .78, INK, 1.2)
    return g


def ic_util(sh, x, y, s, name="세금·수도·전기 고지서"):
    g = group(sh, name); S = g.shapes
    ic_doc(S, x, y, s, lines=2, band=WARN)
    d = shape(S, MSO_SHAPE.TEAR, x + s * .26, y + s * .66, s * .22, s * .22, "5DA9E9", INK, lw=0.75, rot=-45)
    shape(S, MSO_SHAPE.LIGHTNING_BOLT, x + s * .52, y + s * .64, s * .22, s * .26, YEL, INK, lw=0.75)
    return g


def ic_drawing(sh, x, y, s, name="설계도서"):
    g = group(sh, name); S = g.shapes
    rect(S, x, y + s * .1, s, s * .8, "DDE8F6", INK)
    rect(S, x + s * .12, y + s * .22, s * .46, s * .56, None, OWN, lw=1.25)
    line(S, x + s * .35, y + s * .22, x + s * .35, y + s * .78, OWN, 1)
    rect(S, x + s * .62, y + s * .36, s * .26, s * .42, None, OWN, lw=1.25)
    return g


def ic_survey(sh, x, y, s, name="현장조사서"):
    g = group(sh, name); S = g.shapes
    rrect(S, x + s * .12, y + s * .06, s * .7, s * .92, "B98E58", INK, r=0.08)
    rect(S, x + s * .2, y + s * .16, s * .54, s * .76, WHITE, INK, lw=0.75)
    rrect(S, x + s * .34, y, s * .26, s * .14, "8A94A0", INK, r=0.3)
    for i in range(3):
        check(S, x + s * .24, y + s * (.24 + i * .2), s * .14, ARC, ring=False)
        line(S, x + s * .42, y + s * (.31 + i * .2), x + s * .68, y + s * (.31 + i * .2), "9AA3AD", 1.2)
    return g


def ic_person(sh, x, y, s, color=OWN, name="사람"):
    g = group(sh, name); S = g.shapes
    oval(S, x + s * .3, y, s * .4, s * .4, color)
    shape(S, MSO_SHAPE.ROUND_2_SAME_RECTANGLE, x + s * .14, y + s * .46, s * .72, s * .54, color, adj=[0.5, 0])
    return g


def ic_building(sh, x, y, s, color=GOV, name="구청"):
    g = group(sh, name); S = g.shapes
    poly(S, [(x, y + s * .32), (x + s / 2, y + s * .04), (x + s, y + s * .32)], color, None)
    for i in range(4):
        rect(S, x + s * (.1 + i * .22), y + s * .38, s * .12, s * .46, color)
    rect(S, x, y + s * .86, s, s * .12, color)
    return g


def ic_land(sh, x, y, s, name="대지"):
    g = group(sh, name); S = g.shapes
    poly(S, [(x, y + s * .6), (x + s * .5, y + s * .35), (x + s, y + s * .6), (x + s * .5, y + s * .85)], "E3D2B3", INK)
    poly(S, [(x + s * .1, y + s * .6), (x + s * .5, y + s * .4), (x + s * .9, y + s * .6), (x + s * .5, y + s * .8)],
         None, INK, lw=1, dash=MSO_LINE_DASH_STYLE.DASH)
    line(S, x + s * .5, y + s * .6, x + s * .5, y + s * .02, INK, 1.25)
    poly(S, [(x + s * .5, y + s * .02), (x + s * .82, y + s * .12), (x + s * .5, y + s * .22)], WARN, None)
    return g


def ic_road(sh, x, y, s, name="도로"):
    g = group(sh, name); S = g.shapes
    poly(S, [(x + s * .3, y), (x + s * .7, y), (x + s, y + s), (x, y + s)], "8A94A0", None)
    for i in range(3):
        rect(S, x + s * .47, y + s * (.08 + i * .32), s * .06, s * .18, WHITE)
    return g


def ic_shield(sh, x, y, s, name="안전"):
    g = group(sh, name); S = g.shapes
    poly(S, [(x + s * .5, y), (x + s * .92, y + s * .16), (x + s * .86, y + s * .62), (x + s * .5, y + s),
             (x + s * .14, y + s * .62), (x + s * .08, y + s * .16)], "8A94A0", None)
    check(S, x + s * .2, y + s * .2, s * .6, WHITE, ring=False)
    return g


def ic_extinguisher(sh, x, y, s, name="소방"):
    g = group(sh, name); S = g.shapes
    rrect(S, x + s * .28, y + s * .28, s * .44, s * .72, WARN, None, r=0.35)
    rect(S, x + s * .4, y + s * .12, s * .2, s * .18, INK)
    line(S, x + s * .6, y + s * .18, x + s * .9, y + s * .3, INK, 2)
    rect(S, x + s * .34, y + s * .5, s * .32, s * .14, WHITE)
    return g


def ic_clock(sh, x, y, s, name="시간"):
    g = group(sh, name); S = g.shapes
    oval(S, x, y, s, s, WHITE, INK, lw=1.5)
    line(S, x + s / 2, y + s / 2, x + s / 2, y + s * .2, INK, 1.75)
    line(S, x + s / 2, y + s / 2, x + s * .72, y + s * .6, INK, 1.75)
    return g


def ic_stack(sh, x, y, s, color=OWN, name="서류 묶음"):
    g = group(sh, name); S = g.shapes
    for i in range(3):
        rect(S, x + s * (.18 - i * .06), y + s * (.08 + i * .08), s * .7, s * .78, WHITE, INK)
    rect(S, x + s * .06, y + s * .5, s * .7, s * .1, color)
    rect(S, x + s * .36, y + s * .24, s * .1, s * .7, color)
    return g


def ic_stairs(sh, x, y, s, fill="FFD9A0", name="계단"):
    g = group(sh, name); S = g.shapes
    n = 4; st = s / n
    pts = [(x, y + s)]
    for i in range(n):
        pts += [(x + i * st, y + s - (i + 1) * st), (x + (i + 1) * st, y + s - (i + 1) * st)]
    pts += [(x + s, y + s)]
    poly(S, pts, fill, INK)
    return g


def ic_shop(sh, x, y, s, name="가게"):
    g = group(sh, name); S = g.shapes
    rect(S, x + s * .08, y + s * .38, s * .84, s * .58, OTH_L, INK)
    for i in range(4):
        rect(S, x + i * s / 4, y + s * .2, s / 4, s * .2, OTH if i % 2 == 0 else WHITE, INK, lw=0.75)
    rect(S, x + s * .2, y + s * .56, s * .26, s * .4, WHITE, INK, lw=1)
    rect(S, x + s * .56, y + s * .54, s * .26, s * .2, WHITE, INK, lw=1)
    return g


def ic_coin(sh, x, y, s, name="납부"):
    o = oval(sh, x, y, s, s, YEL, INK, lw=1.25)
    o.name = name
    fill_tf(o.text_frame, "₩", s * 1.6, INK, True, "c", "m", margin=(0, 0))
    return o


def ic_certificate(sh, x, y, s, name="사용승인서"):
    g = group(sh, name); S = g.shapes
    ic_doc(S, x, y, s, lines=2, band=NAVY)
    oval(S, x + s * .48, y + s * .62, s * .3, s * .3, NAVY, None)
    oval(S, x + s * .55, y + s * .69, s * .16, s * .16, WHITE, None)
    return g


def ic_hammer(sh, x, y, s, name="공사"):
    g = group(sh, name); S = g.shapes
    rect(S, x + s * .44, y + s * .3, s * .12, s * .7, "B98E58", INK, lw=1, rot=35)
    rect(S, x + s * .22, y + s * .12, s * .5, s * .2, "8A94A0", INK, lw=1, rot=35)
    return g


# ── Phosphor 아이콘(MIT) → PPT 벡터 도형 ─────────────────
from pathlib import Path as _P
_ICON_DIR = _P(__file__).resolve().parent.parent / "assets" / "icons"
_ICON_CACHE = {}


def _icon_contours(name, steps=10):
    """SVG path를 꼭짓점 목록(256 단위)들로 변환. 곡선은 steps개 점으로 근사."""
    if name in _ICON_CACHE:
        return _ICON_CACHE[name]
    from svgpathtools import svg2paths
    paths, _ = svg2paths(str(_ICON_DIR / f"{name}.svg"))
    contours = []
    for pth in paths:
        for sub in pth.continuous_subpaths():
            pts = [sub[0].start]
            for seg in sub:
                n = 1 if type(seg).__name__ == "Line" else steps
                pts += [seg.point(k / n) for k in range(1, n + 1)]
            contours.append([(p.real, p.imag) for p in pts])
    _ICON_CACHE[name] = contours
    return contours


def icon(sh, name, x, y, s, color=NAVY, name_kr=None):
    """한 변 s(mm) 정사각형 안에 아이콘을 채운 벡터 도형 1개로 그린다(구멍 포함)."""
    cs = _icon_contours(name)
    k = Mm(s) / 256.0
    ff = sh.build_freeform(cs[0][0][0], cs[0][0][1], scale=k)
    for i, c in enumerate(cs):
        if i:
            ff.move_to(c[0][0], c[0][1])
        ff.add_line_segments(c[1:], close=True)
    shp = ff.convert_to_shape(Mm(x), Mm(y))
    _nostyle(shp)
    shp.fill.solid(); shp.fill.fore_color.rgb = rgb(color)
    shp.line.fill.background()
    shp.name = name_kr or name
    return shp


def badge(sh, name, x, y, s, color=NAVY, bg=None, ratio=0.58, name_kr=None):
    """원형 배지 + 아이콘. bg 없으면 color의 연한 톤."""
    g = group(sh, name_kr or name)
    oval(g.shapes, x, y, s, s, bg or tint(color))
    i = s * ratio
    icon(g.shapes, name, x + (s - i) / 2, y + (s - i) / 2, i, color)
    return g


def tint(h, t=0.85):
    r, g_, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    f = lambda v: int(v + (255 - v) * t)
    return f"{f(r):02X}{f(g_):02X}{f(b):02X}"
