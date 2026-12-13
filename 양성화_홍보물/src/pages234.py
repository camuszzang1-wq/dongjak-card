# build.py 안에서 실행되는 2~4쪽 정의 (같은 이름공간 사용)


# ═════════════════════════ 2쪽 ═════════════════════════
def page2():
    s, S = new_page(2, "집 크기와 제외 조건을 확인하세요",
                    "크기 기준에 맞아도 **주소·과거 양성화·체납** 조건에 걸리면 원칙적으로 제외됩니다.")

    # ── 면적 기준 3유형 (같은 형식) ──
    head(S, 12, 36, 186, "집 크기 기준 — 주택 유형마다 ^^재는 넓이^^가 달라요")
    cards = [
        ("단독·다중주택", "165㎡", "**연면적**\n(건물 전체 바닥 넓이의 합)", "single"),
        ("다가구주택", "660㎡", "**연면적**\n(건물 전체 바닥 넓이의 합)", "multi"),
        ("다세대주택", "85㎡", "**세대당 전용면적**\n(한 세대만 쓰는 넓이)", "unit"),
    ]
    for i, (nm, num, what, k) in enumerate(cards):
        cx, cy, cw = 12 + i * 64, 48, 58
        rrect(S, cx, cy, cw, 54, WHITE, LINE, r=0.08, lw=1)
        text(S, cx, cy + 1.5, cw, 7, nm, 14, NAVY, True, "c")
        mid = cx + cw / 2
        if k == "single":
            ic_house(S, mid - 9, cy + 9, 18, RES_L, name="단독·다중주택")
            bl, br = mid - 7.6, mid + 7.6
        elif k == "multi":
            g = group(S, "다가구주택"); G = g.shapes
            poly(G, [(mid - 17, cy + 16), (mid, cy + 9), (mid + 17, cy + 16)], RES_L, INK)
            rect(G, mid - 15, cy + 16, 30, 11, RES_L, INK)
            rect(G, mid - 15, cy + 21.5, 30, 0.01, None, INK, lw=0.75)
            for wx in (-12, -3, 6):
                rect(G, mid + wx, cy + 17.5, 5, 3, WHITE, INK, lw=0.75)
                rect(G, mid + wx, cy + 23, 5, 3, WHITE, INK, lw=0.75)
            bl, br = mid - 15, mid + 15
        else:
            g = group(S, "다세대주택"); G = g.shapes
            for r_ in range(3):
                for c_ in range(3):
                    u = rect(G, mid - 13.5 + c_ * 9, cy + 9 + r_ * 6, 9, 6, RES_L, INK, lw=0.75)
            u = rect(G, mid - 13.5 + 9, cy + 9 + 6, 9, 6, RES_L, NAVY, lw=2.25)
            hatch(u, "9DB4CC", RES_L)
            bl, br = mid - 4.5, mid + 4.5
        # 재는 범위: 치수선
        line(S, bl, cy + 29.5, br, cy + 29.5, NAVY, 1.5, end="triangle", start="triangle", size="sm")
        line(S, bl, cy + 27.5, bl, cy + 31.5, NAVY, 1)
        line(S, br, cy + 27.5, br, cy + 31.5, NAVY, 1)
        text(S, cx, cy + 31, cw, 11, f"{num} 이하", 25, NAVY, True, "c", "m")
        text(S, cx, cy + 42, cw, 11.5, what, 12, INK, align="c", spacing=1.0)

    # ── 위반면적 포함 (덧셈 구조) ──
    pic(S, A / "architect_tape.png", 10, 104, h=38)
    text(S, 44, 104, 150, 7, "위반면적도 **포함**해서 잽니다", 14, NAVY)
    ya = 112
    b1 = rect(S, 44, ya, 36, 11, RES_L, INK)
    text(S, 44, ya, 36, 11, "허가받은 부분", 12, INK, True, "c", "m")
    shape(S, MSO_SHAPE.MATH_PLUS, 82, ya + 2, 7, 7, NAVY)
    b2 = rect(S, 91, ya, 40, 11, None, WARN, lw=1.5, dash=DASH.DASH); hatch(b2, "F2B8B4", WHITE)
    text(S, 91, ya, 40, 11, "위반 부분\n(허가 없이 늘린 곳 등)", 11, INK, True, "c", "m", spacing=1.0)
    shape(S, MSO_SHAPE.MATH_EQUAL, 133, ya + 2, 7, 7, NAVY)
    text(S, 142, ya, 56, 11, "이 둘을 **합친 넓이**를\n기준과 비교", 12, INK, anchor="m", spacing=1.0)

    # ── 165~330 범위 막대 ──
    yb = 128
    k = 108 / 330
    text(S, 44, yb - 0.5, 60, 6, "단독·다중주택이 165㎡를 넘으면?", 12, INK, True)
    rect(S, 44, yb + 6, 165 * k, 8, GOV_L, NAVY, lw=1)
    text(S, 44, yb + 6, 165 * k, 8, "165㎡ 이하: 기준", 11, NAVY, True, "c", "m")
    r2 = rect(S, 44 + 165 * k, yb + 6, 165 * k, 8, None, GRAY, lw=1, dash=DASH.DASH); hatch(r2, "D5DAE1", WHITE)
    text(S, 44 + 165 * k, yb + 6, 165 * k, 8, "165㎡ 초과 ~ 330㎡ 이하", 11, INK, True, "c", "m")
    for v in (0, 165, 330):
        text(S, 44 + v * k - 8, yb + 14, 16, 5, str(v), 10, GRAY, align="c")
    text(S, 155, yb + 4, 43, 14, "**조례로 정할 범위**\n→ 건축과 확인 필요", 12, INK, spacing=1.0, anchor="m")

    # ── 제외 조건 ──
    head(S, 12, 148, 186, "이런 경우는 ^^원칙적으로 제외^^돼요")

    def rowlabel(y, t, icons):
        for f, dx, sz in icons:
            f(S, 14 + dx, y, sz)
        text(S, 12, y + 14, 32, 12, t, 13, INK, True, "c", spacing=1.0)

    def result(x, y, t, sub=None):
        xmark(S, x, y, 7)
        text(S, x + 8, y - 0.5, 40, 8, t, 13, WARN, True, anchor="m")
        if sub:
            text(S, x, y + 7.5, 46, 11, sub, 11.5, INK, spacing=1.0)

    # 가. 주소
    y = 160
    rowlabel(y, "가. 주소", [(ic_map, 2, 14)])
    chips = [("도시·군계획시설 부지 (도로·공원 등)", 64), ("개발제한구역", 30),
             ("도시개발구역", 30), ("정비구역", 22), ("보전산지 등", 28)]
    pos = [(46, y), (112, y), (46, y + 8.5), (78, y + 8.5), (102, y + 8.5)]
    for (t, w), (px, py) in zip(chips, pos):
        box(S, px, py, w, 7, t, WARN_L, None, size=12, r=0.3)
    line(S, 144, y + 7.5, 152, y + 7.5, INK, 1.75, end="triangle")
    result(154, y + 4, "원칙적 제외")
    line(S, 170, y + 12, 170, y + 19, INK, 1.25, end="triangle", dash=DASH.DASH, size="sm")
    box(S, 46, y + 19, 152, 8,
        "**단, 법 제3조제2항의 예외**에 해당하는지는 → **실제 건물 주소**로 확인하세요", WHITE, INK, size=12,
        r=0.3, lw=1, dash=DASH.DASH)

    # 나. 과거 양성화 (AND)
    y = 193
    rowlabel(y, "나. 과거\n양성화", [(ic_certificate, -1, 13), (ic_key, 14, 13)])
    box(S, 46, y, 60, 19, "2026년 12월 17일 전에 폐지된\n**양성화 특별조치법**에 따른\n**사용승인**을 받음",
        GOV_L, None, size=12, r=0.12)
    oval(S, 108, y + 5.5, 9, 9, NAVY)
    shape(S, MSO_SHAPE.MATH_PLUS, 109.5, y + 7, 6, 6, WHITE)
    text(S, 104, y + 15, 17, 5, "그리고", 11, NAVY, True, "c")
    box(S, 119, y, 33, 19, "승인 이후\n**소유권 변동\n없음**", GOV_L, None, size=12, r=0.12)
    # 두 조건을 묶는 괄호
    poly(S, [(46, y + 21), (46, y + 23), (152, y + 23), (152, y + 21)], None, NAVY, lw=1.5, close=False)
    line(S, 99, y + 23, 99, y + 25.5, NAVY, 1.5)
    text(S, 46, y + 24.5, 106, 6, "두 조건에 **모두** 해당하는 건물", 12, NAVY, align="c")
    path(S, [(152, y + 23), (156, y + 23), (156, y + 12), (158, y + 12)], NAVY, 1.75, end="triangle", size="sm")
    result(160, y + 8.5, "제외")

    # 다. 체납 (원칙 → 예외)
    y = 227
    rowlabel(y, "다. 체납", [(ic_bill, 2, 14)])
    box(S, 46, y, 68, 12, "**소유자**의 과태료·이행강제금\n**체납**", GOV_L, None, size=12, r=0.15)
    line(S, 114, y + 6, 122, y + 6, INK, 1.75, end="triangle")
    result(124, y + 2.5, "원칙적 제외")
    path(S, [(80, y + 12), (80, y + 18.5), (88, y + 18.5)], INK, 1.25, end="triangle", dash=DASH.DASH, size="sm")
    box(S, 46, y + 15, 30, 7, "단, 예외", DATE_L, None, size=12, bold=True, r=0.3, color=INK)
    box(S, 89, y + 14, 109, 9.5, "**1년 안에 모두 납부**하는 조건으로 사용승인 가능", WHITE, INK, size=12,
        r=0.3, lw=1, dash=DASH.DASH)

    # ── 과태료 ──
    head(S, 12, 256, 186, "과태료는 이렇게 정해요")
    pic(S, A / "grandpa_bill.png", 12, 266, h=27)
    for i in range(5):
        ic_bill(S, 38 + i * 6.3, 268, 9, name=f"이행강제금 {i+1}회")
    text(S, 36, 278, 48, 7, "이행강제금 **5회분** 기준", 13, INK)
    oval(S, 85, 269, 8, 8, NAVY)
    shape(S, MSO_SHAPE.MATH_MINUS, 86, 270, 6, 6, WHITE)
    ic_bill(S, 96, 267, 10, name="이미 낸 이행강제금")
    check(S, 102, 273, 5, OWN)
    text(S, 108, 266.5, 46, 12, "이미 낸 이행강제금\n**법에서 정한 경우** 차감", 12, INK, spacing=1.0)
    rrect(S, 156, 265, 42, 26, DATE_L, None, r=0.1)
    text(S, 157.5, 266, 39, 24, "**부과 이력·추가 위반 여부**에 따라 금액이 달라져요.\n→ 4쪽 4단계에서 부과",
         11.5, INK, spacing=1.05, anchor="m")


# ═════════════════════════ 3쪽 ═════════════════════════
def page3():
    s, S = new_page(3, "무엇을 찾아서, 누구에게 맡기나요?",
                    "주민이 찾는 옛 자료와 건축사가 작성하는 서류가 **하나의 신고서류 묶음**으로 모입니다.")

    # 왼쪽: 주민이 찾는 자료
    box(S, 12, 36, 88, 9, "소유자(주민)가 찾는 자료", OWN, None, size=14, bold=True, color=WHITE, r=0.3)
    box(S, 112, 36, 86, 9, "건축사가 작성하는 서류", ARC, None, size=14, bold=True, color=WHITE, r=0.3)
    line(S, 100.5, 40.5, 111.5, 40.5, INK, 1.75, end="triangle", size="sm")
    text(S, 92, 45, 28, 5, "작성 의뢰", 11, INK, True, "c")

    ic_calendar(S, 13, 48, 10)
    text(S, 25, 47.5, 75, 11, "목적: **2023.12.31 당시\n사실상 완공**됐음을 확인", 12, INK, spacing=1.0)
    pic(S, A / "grandpa_magnifier.png", 12, 59, h=36)
    bubble(S, 52, 63, 46, 15, "그때 고지서랑\n공사 사진이\n어디 있더라…", (44, 72), size=11.5)

    items = [
        (ic_util, "재산세 등 **세금·수도·전기**\n고지서"),
        (lambda S_, x, y, s_: ic_photo(S_, x, y, s_, aerial=True, name="항공측량사진"),
         "**항공측량사진** 등 공공기관\n에서 확인 가능한 자료"),
        (ic_contract, "당시 **시공사와 쓴 계약서**"),
        (ic_photo, "**공사 사진**"),
        (ic_receipt, "**공사대금 완납 영수증**"),
    ]
    y0, rh = 98, 11.5
    for i, (f, t) in enumerate(items):
        y = y0 + i * rh
        f(S, 14, y + 0.5, 10)
        text(S, 26, y, 66, 11, t, 12, INK, anchor="m", spacing=1.0)
        line(S, 88, y + 5.5, 98, y + 5.5, OWN, 1.25)
    line(S, 98, y0 + 5.5, 98, 238, OWN, 2)
    rrect(S, 12, 157, 84, 15, OWN_L, None, r=0.12)
    text(S, 13.5, 157.5, 82, 14, "※ **예시**예요. 전부 내야 하는 목록도, 아무 자료 하나면 되는 것도 아니에요. **갖고 있는 자료로 입증되는지 상담**하세요.",
         11, INK, spacing=1.0, anchor="m")

    # 오른쪽: 건축사 서류
    pic(S, A / "architect_drawing.png", 150, 48, h=42)
    bubble(S, 113, 52, 38, 15, "현장을 조사하고\n도면과 신고서를\n작성해요", (152, 66), size=11.5)
    docs = [
        (ic_drawing, "**설계도서**\n(건축사가 작성)"),
        (ic_doc, "**특정건축물신고서**\n시행령 서식 1"),
        (ic_survey, "**특정건축물 현장조사서**\n시행령 서식 2"),
    ]
    for i, (f, t) in enumerate(docs):
        y = 98 + i * 14
        f(S, 115, y + 1, 11)
        text(S, 128, y, 70, 13, t, 12.5, INK, anchor="m", spacing=1.0)
        line(S, 108, y + 6.5, 114, y + 6.5, ARC, 1.25)
    line(S, 108, 104.5, 108, 238, ARC, 2)

    # 해당할 때 추가하는 서류
    text(S, 12, 177, 80, 7, "**해당할 때** 추가하는 서류", 14, NAVY)
    rrect(S, 12, 185, 82, 44, PAPER, GRAY, r=0.08, lw=1, dash=DASH.DASH)
    ic_land(S, 16, 189, 16)
    text(S, 34, 188, 58, 20, "**대지(땅)의 소유 또는\n사용 권리**를\n증명하는 서류", 12.5, INK, spacing=1.05, anchor="m")
    text(S, 15, 213, 77, 12, "해당 여부는 상담에서 확인하세요.", 11.5, GRAY, spacing=1.0)
    line(S, 94, 207, 97.5, 207, GRAY, 1.5, end="triangle", dash=DASH.DASH, size="sm")

    rrect(S, 116, 177, 82, 52, PAPER, GRAY, r=0.06, lw=1, dash=DASH.DASH)
    # 공용부분 그림: 두 세대 사이 계단·복도
    g = group(S, "집합건물 공용부분"); G = g.shapes
    bx, by = 120, 180
    rect(G, bx, by, 34, 22, WHITE, INK)
    for r_ in range(2):
        rect(G, bx, by + r_ * 11, 12, 11, RES_L, INK, lw=1)
        rect(G, bx + 22, by + r_ * 11, 12, 11, RES_L, INK, lw=1)
    cm = rect(G, bx + 12, by, 10, 22, "FFE3B3", INK, lw=1.5)
    ic_stairs(G, bx + 13, by + 12.5, 8)
    ic_stairs(G, bx + 13, by + 1.5, 8)
    text(S, bx - 2, by + 22.3, 38, 6, "↑ 공용부분", 11.5, "9A5B00", True, "c")
    for i in range(4):
        ic_person(S, 158 + (i % 2) * 8, 181 + (i // 2) * 9, 7, OWN, name="구분소유자")
    line(S, 175, 190, 180, 190, INK, 1.5, end="triangle", size="sm")
    ic_doc(S, 181, 183, 13, name="결의 증명서류")
    text(S, 156, 199, 42, 8, "법정 결의", 12, INK, True, "c")
    text(S, 118, 207.5, 79, 21,
         "**공용부분**(계단·복도처럼 함께 쓰는 부분)을 변경했다면 → **법정 결의**가 있었음을 증명하는 서류\n"
         "근거: 「집합건물의 소유 및 관리에 관한 법률」\n제15조제1항",
         11, INK, spacing=1.0)
    line(S, 116, 203, 108.5, 203, GRAY, 1.5, end="triangle", dash=DASH.DASH, size="sm")
    text(S, 116, 229.5, 82, 6, "이웃 한 명의 동의가 아닌 **법정 결의**가 필요해요", 11, WARN, align="c")

    # 하나의 묶음
    path(S, [(98, 238), (98, 241)], OWN, 2)
    path(S, [(108, 238), (108, 241)], ARC, 2)
    ic_stack(S, 92, 240, 22, NAVY)
    text(S, 73, 263, 60, 12, "특정건축물 양성화\n**신고서류 묶음**", 13, NAVY, align="c", spacing=1.0)
    line(S, 116, 251, 136, 251, INK, 2, end="triangle")
    pic(S, A / "grandma_handing.png", 135, 238, h=32)
    ic_building(S, 176, 245, 18)
    text(S, 162, 265, 36, 12, "소유자가\n**구청에 신고**", 12.5, INK, align="c", spacing=1.0)
    rrect(S, 12, 245, 74, 30, PAPER, None, r=0.1)
    text(S, 14, 246, 70, 28, "어떤 자료가 필요한지, 갖고 있는 자료로 충분한지는 **지원상담센터**에서 함께 확인하세요.\n(4쪽 상담 안내)",
         12, INK, spacing=1.05, anchor="m")


# ═════════════════════════ 4쪽 ═════════════════════════
def page4():
    s, S = new_page(4, "신고 기간 · 처리 순서 · 상담 연락처")

    # ── 신고 기간 ──
    rrect(S, 12, 28, 186, 28, DATE_L, None, r=0.12)
    text(S, 16, 29.5, 60, 7, "신고 기간", 14, NAVY, True)
    ic_calendar(S, 17, 37, 15, name="시작일")
    text(S, 34, 36.5, 52, 16, "시작\n**2026.12.17**", 17, INK, spacing=1.0, anchor="m")
    shape(S, MSO_SHAPE.RIGHT_ARROW, 86, 38, 52, 13, DATE, None, adj=[0.5, 0.4])
    text(S, 86, 38, 46, 13, "18개월", 18, WHITE, True, "c", "m")
    ic_calendar(S, 141, 37, 15, accent=WARN, name="마감일")
    text(S, 158, 36.5, 40, 16, "마감\n**2028.6.16**", 17, INK, spacing=1.0, anchor="m")

    # ── 처리 순서: 주체 3줄 × 6단계 ──
    head(S, 12, 60, 186, "처리 순서 — 서류가 이렇게 오가요")
    lanes = [("건축사", ARC, ARC_L), ("소유자", OWN, OWN_L), ("구청\n건축과", GOV, GOV_L)]
    ly = {"건축사": 95, "소유자": 113, "구청": 131}
    lh = 16
    x0, cw = 37, 27
    for (nm, c, cl), yy in zip(lanes, ly.values()):
        rect(S, x0, yy - lh / 2, cw * 6 - 1, lh, cl, None)
        rrect(S, 12, yy - lh / 2, 23, lh, c, None, r=0.15)
        text(S, 12, yy - lh / 2, 23, lh, nm, 12.5, WHITE, True, "c", "m", spacing=1.0)
    steps = [
        ("서류 작성\n의뢰", "소유자", "건축사", ic_doc),
        ("특정건축물\n양성화 신고", "소유자", "구청", ic_stack),
        ("건축위원회\n심의", "구청", "구청", None),
        ("과태료\n부과", "구청", "소유자", ic_bill),
        ("과태료\n납부", "소유자", "구청", ic_coin),
        ("사용승인서\n교부", "구청", "소유자", ic_certificate),
    ]
    for i, (t, a, b, f) in enumerate(steps):
        cx = x0 + i * cw + (cw - 1) / 2
        numdot(S, cx - 3.5, 71.5, 7, i + 1, NAVY, 12)
        text(S, cx - 13.5, 78, 27, 10, t, 12, INK, True, "c", spacing=1.0)
        if i < 5:
            line(S, cx + 4.5, 75, cx + cw - 4.5, 75, LINE, 1.5, end="triangle", size="sm")
        if f is None:
            g = group(S, "건축위원회 심의")
            for j in range(3):
                ic_person(g.shapes, cx - 9 + j * 6, ly["구청"] - 5.5, 6, GOV)
            rect(g.shapes, cx - 10, ly["구청"] + 1, 20, 3, "B98E58", None)
        else:
            ya, yb_ = ly[a], ly[b]
            dirn = 1 if yb_ > ya else -1
            oval(S, cx - 1.8, ya - 1.8, 3.6, 3.6, INK)
            line(S, cx, ya, cx, yb_ - dirn * 3, INK, 2, end="triangle")
            f(S, cx + 1.5, (ya + yb_) / 2 - 4.5, 8.5)
        text(S, cx - 13.5, 140, 27, 6, f"{'구청 건축과' if a == b else a + '→' + b}", 10.5, GRAY, True, "c")
    # 6단계 조건
    c6 = x0 + 5 * cw + (cw - 1) / 2
    path(S, [(c6, 146), (c6, 149)], DATE, 1.5)
    box(S, 120, 149, 78, 9, "**기준에 맞으면**, 신고받은 날부터 **30일 이내**", DATE_L, DATE, size=12, r=0.3, lw=1)
    text(S, 12, 150, 104, 8, "신고했다고 모두 승인되는 것은 아니에요.", 11.5, GRAY)

    # ── 상담 ──
    head(S, 12, 159.5, 186, "상담 — 서류 준비 전에 먼저 물어보세요")
    rows = [
        (ic_building, "**동작구 건축사 특정건축물 지원상담센터**\n동작구청 건축과"),
        (ic_pin, "**장승배기로 70, 8층**"),
        (ic_clock, "매주 **월~금 오후 2시~5시**"),
        (lambda S_, x, y, s_: [ic_person(S_, x, y + 1, s_ * .55, OWN), ic_person(S_, x + s_ * .45, y + 1, s_ * .55, OWN)],
         "**선착순** 상담"),
    ]
    pos = [(12, 170, 100), (114, 170, 84), (12, 181, 100), (114, 181, 84)]
    for (f, t), (px, py, w) in zip(rows, pos):
        f(S, px + 1, py + 0.5, 9)
        text(S, px + 12, py - 0.5, w - 12, 11, t, 12.5, INK, anchor="m", spacing=1.0)

    # ── 동별 전화번호 (단일 표) ──
    text(S, 12, 192, 186, 7, "**건물이 있는 동**의 담당 전화번호", 14, NAVY)
    data = [
        ("노량진1동", "02-820-9004"), ("노량진2동", "02-820-9003"),
        ("상도1동, 상도2동", "02-820-9009"), ("상도3동", "02-820-9010"),
        ("상도4동", "02-820-9012"), ("대방동", "02-820-9011"),
        ("신대방1동", "02-820-9006"), ("신대방2동", "02-820-9005"),
        ("사당1동, 흑석동", "02-820-9014"), ("사당2동, 사당3동, 동작동", "02-820-9017"),
        ("사당4동, 사당5동", "02-820-9015"), ("", ""),
    ]
    nrow = 6
    tbl = S.add_table(nrow + 1, 4, Mm(12), Mm(199.5), Mm(186), Mm(7 * (nrow + 1))).table
    widths = [56, 37, 56, 37]
    for j, w in enumerate(widths):
        tbl.columns[j].width = Mm(w)
    for r_ in range(nrow + 1):
        tbl.rows[r_].height = Mm(7.4)
    hdr = ["담당 동", "전화번호", "담당 동", "전화번호"]
    for j in range(4):
        c = tbl.cell(0, j)
        c.margin_top = c.margin_bottom = Mm(0.4)
        c.fill.solid(); c.fill.fore_color.rgb = rgb(NAVY)
        fill_tf(c.text_frame, hdr[j], 12, WHITE, True, "c", "m", margin=(1, 0.2))
    for i, (dong, tel) in enumerate(data):
        r_, cblk = i % nrow + 1, (i // nrow) * 2
        for j, v in enumerate((dong, tel)):
            c = tbl.cell(r_, cblk + j)
            c.margin_top = c.margin_bottom = Mm(0.4)
            c.fill.solid(); c.fill.fore_color.rgb = rgb(WHITE if r_ % 2 else PAPER)
            fill_tf(c.text_frame, v, 12.5 if j else 12, INK, bool(j), "l" if j == 0 else "c", "m", margin=(1.2, 0.2))

    # ── 마지막 안내 ──
    rrect(S, 12, 257.5, 186, 33, PAPER, None, r=0.08)
    text(S, 15, 258.5, 180, 30,
         "자세한 내용은 **동작구청 홈페이지**에서 확인하세요.\n"
         "이 안내만으로 양성화가 **확정되거나 보장되지는 않습니다.** 신청서류와 관계 법령 검토 및 심의를 거쳐 최종 결정합니다.\n"
         "근거: 「특정건축물 정리에 관한 특별조치법」 및 시행령",
         11.5, INK, spacing=1.1, para_space=2)
    text(S, 98, 282.5, 97, 7, "2026년 12월 · **서울특별시 동작구청장**", 12.5, NAVY, align="r")
