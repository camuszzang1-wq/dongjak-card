"""캐릭터 SVG 생성기 — 할아버지·할머니·여성 건축사.
같은 신체 틀에 팔 위치와 소품만 바꿔 장면별 '행동'을 만든다.
글자는 그림에 넣지 않는다(모든 글자는 PPTX 텍스트로 처리).
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#33373D"
SKIN = "#F5CBA7"
SW = 3  # 외곽선 굵기

STYLE = {
    "grandpa": dict(top="#F3EEDC", vest="#CDAE7C", pants="#4E5258", hair="#F2F2F2", shoe="#4A3B30"),
    "grandma": dict(top="#F7F7F2", vest=None, pants="#3E4552", hair="#7A4E2D", shoe="#EDEDED"),
    "architect": dict(top="#6B6E46", vest=None, pants="#3C4048", hair="#2E211A", shoe="#2A2A2A"),
}


def arm(points, color):
    d = "M" + " L".join(f"{x},{y}" for x, y in points)
    hx, hy = points[-1]
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="21" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{hx}" cy="{hy}" r="9" fill="{SKIN}" stroke="{INK}" stroke-width="{SW}"/>')


def legs(c, lean=0, sit=False):
    s = ""
    if sit:
        return s
    for x in (84, 116):
        s += f'<rect x="{x-11+lean}" y="182" width="22" height="88" rx="9" fill="{c["pants"]}" stroke="{INK}" stroke-width="{SW}"/>'
        s += f'<ellipse cx="{x+4+lean}" cy="274" rx="17" ry="9" fill="{c["shoe"]}" stroke="{INK}" stroke-width="{SW}"/>'
    return s


def torso(c, who):
    s = f'<path d="M64,112 Q100,98 136,112 L140,190 L60,190 Z" fill="{c["top"]}" stroke="{INK}" stroke-width="{SW}"/>'
    if who == "grandpa":
        s += (f'<path d="M64,112 Q78,104 88,103 L100,140 L112,103 Q122,104 136,112 L140,190 L60,190 Z" '
              f'fill="{c["vest"]}" stroke="{INK}" stroke-width="{SW}"/>')
        for y in (150, 166):
            s += f'<circle cx="100" cy="{y}" r="3" fill="{INK}"/>'
    if who == "grandma":
        s += '<clipPath id="tc"><path d="M64,112 Q100,98 136,112 L140,190 L60,190 Z"/></clipPath><g clip-path="url(#tc)">'
        for y in range(112, 192, 11):
            s += f'<rect x="55" y="{y}" width="90" height="5" fill="#34496E"/>'
        s += '</g>'
        s += f'<path d="M64,112 Q100,98 136,112 L140,190 L60,190 Z" fill="none" stroke="{INK}" stroke-width="{SW}"/>'
        s += f'<path d="M88,104 Q100,116 112,104" fill="{SKIN}" stroke="{INK}" stroke-width="2"/>'
    if who == "architect":

        s += f'<rect x="92" y="150" width="16" height="20" rx="2" fill="#FFFFFF" stroke="{INK}" stroke-width="2"/>'
        s += f'<rect x="95" y="154" width="10" height="5" fill="#2F6DB5"/>'
    return s


def head(c, who, tilt=0, look=0):
    cx, cy = 100 + tilt, 66
    s = f'<g transform="rotate({tilt*0.6} {cx} {cy+30})">'
    s += f'<rect x="{cx-9}" y="{cy+24}" width="18" height="16" fill="{SKIN}" stroke="{INK}" stroke-width="{SW}"/>'
    if who == "grandma":  # 짧은 곱슬머리(뒤)
        for dx_, dy_ in ((-30, -14), (30, -14), (-34, 6), (34, 6), (-22, -30), (22, -30), (0, -38)):
            s += f'<circle cx="{cx+dx_}" cy="{cy+dy_}" r="13" fill="{c["hair"]}" stroke="{INK}" stroke-width="{SW}"/>'
    if who == "architect":  # 낮게 묶은 머리
        s += f'<ellipse cx="{cx-30}" cy="{cy+30}" rx="10" ry="16" fill="{c["hair"]}" stroke="{INK}" stroke-width="{SW}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="32" fill="{SKIN}" stroke="{INK}" stroke-width="{SW}"/>'
    # 귀
    for ex in (cx-32, cx+32):
        s += f'<circle cx="{ex}" cy="{cy+4}" r="6" fill="{SKIN}" stroke="{INK}" stroke-width="2"/>'
    ex = look
    if who == "grandpa":
        s += f'<path d="M{cx-34},{cy-2} Q{cx-36},{cy-22} {cx-22},{cy-26} L{cx-20},{cy-8} Z" fill="{c["hair"]}" stroke="{INK}" stroke-width="2"/>'
        s += f'<path d="M{cx+34},{cy-2} Q{cx+36},{cy-22} {cx+22},{cy-26} L{cx+20},{cy-8} Z" fill="{c["hair"]}" stroke="{INK}" stroke-width="2"/>'
        s += f'<path d="M{cx-18},{cy-12} L{cx-6},{cy-14} M{cx+6},{cy-14} L{cx+18},{cy-12}" stroke="#CFCFCF" stroke-width="5" stroke-linecap="round"/>'
        for gx in (cx-12, cx+12):
            s += f'<circle cx="{gx+ex}" cy="{cy}" r="9" fill="#FFFFFF" fill-opacity="0.4" stroke="{INK}" stroke-width="2.5"/>'
        s += f'<line x1="{cx-3+ex}" y1="{cy}" x2="{cx+3+ex}" y2="{cy}" stroke="{INK}" stroke-width="2.5"/>'
        s += f'<path d="M{cx-14},{cy+16} Q{cx},{cy+8} {cx+14},{cy+16} Q{cx},{cy+22} {cx-14},{cy+16} Z" fill="#F2F2F2" stroke="{INK}" stroke-width="1.5"/>'
    else:
        if who == "grandma":
            for dx_, dy_ in ((-20, -20), (-6, -26), (8, -26), (21, -19), (28, -8), (-28, -8)):
                s += f'<circle cx="{cx+dx_}" cy="{cy+dy_}" r="10" fill="{c["hair"]}" stroke="{INK}" stroke-width="2"/>'
        if who == "architect":
            s += f'<path d="M{cx-34},{cy+6} Q{cx-36},{cy-34} {cx},{cy-34} Q{cx+36},{cy-34} {cx+34},{cy+6} Q{cx+26},{cy-16} {cx+4},{cy-20} Q{cx-22},{cy-16} {cx-34},{cy+6} Z" fill="{c["hair"]}" stroke="{INK}" stroke-width="{SW}"/>'
        s += f'<path d="M{cx-8},{cy+16} Q{cx},{cy+22} {cx+8},{cy+16}" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>'
    for gx in (cx-12, cx+12):
        s += f'<circle cx="{gx+ex}" cy="{cy+2}" r="3" fill="{INK}"/>'
    s += f'<circle cx="{cx-20}" cy="{cy+12}" r="5" fill="#F29C8F" opacity="0.5"/><circle cx="{cx+20}" cy="{cy+12}" r="5" fill="#F29C8F" opacity="0.5"/>'
    s += "</g>"
    return s


def svg(body, w=220, h=290, x0=-10):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} 0 {w} {h}" width="{w*4}" height="{h*4}">{body}</svg>'


def person(who, arms_back, arms_front, props_back="", props_front="", tilt=0, look=0):
    c = STYLE[who]
    return props_back + arms_back + legs(c) + torso(c, who) + head(c, who, tilt, look) + arms_front + props_front


def paper(x, y, w, h, rot=0, lines=3):
    s = f'<g transform="rotate({rot} {x+w/2} {y+h/2})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#FFFFFF" stroke="{INK}" stroke-width="2.5"/>'
    for i in range(lines):
        s += f'<line x1="{x+5}" y1="{y+8+i*7}" x2="{x+w-5}" y2="{y+8+i*7}" stroke="#9AA3AD" stroke-width="2"/>'
    return s + "</g>"


def build():
    files = {}
    # 1) 할아버지: 옥상방 옛 사진을 들고 확인
    photo = ('<g transform="rotate(-4 100 150)"><rect x="66" y="122" width="70" height="54" rx="3" fill="#FFFFFF" stroke="#33373D" stroke-width="3"/>'
             '<rect x="72" y="128" width="58" height="42" fill="#DCEBF7"/>'
             '<rect x="84" y="146" width="34" height="24" fill="#E8DCC6" stroke="#33373D" stroke-width="2"/>'
             '<rect x="94" y="134" width="16" height="12" fill="#2E8B57" stroke="#33373D" stroke-width="2"/>'
             '<circle cx="122" cy="136" r="5" fill="#F3C44B"/></g>')
    files["grandpa_photo"] = svg(person("grandpa",
                                        arm([(70, 120), (60, 160), (72, 160)], STYLE["grandpa"]["top"]),
                                        arm([(130, 120), (146, 160), (132, 162)], STYLE["grandpa"]["top"]),
                                        props_front=photo, look=0))
    # 2) 할머니: 가게 물건 상자를 옮김
    box = ('<rect x="58" y="132" width="84" height="56" rx="3" fill="#D9A866" stroke="#33373D" stroke-width="3"/>'
           '<line x1="58" y1="146" x2="142" y2="146" stroke="#B9874A" stroke-width="3"/>'
           '<rect x="94" y="132" width="12" height="14" fill="#F1E3C6" stroke="#33373D" stroke-width="2"/>'
           '<rect x="66" y="118" width="16" height="16" fill="#F3C44B" stroke="#33373D" stroke-width="2"/>'
           '<rect x="114" y="114" width="12" height="20" fill="#7FB3D5" stroke="#33373D" stroke-width="2"/>')
    files["grandma_box"] = svg(person("grandma",
                                      arm([(68, 118), (52, 150), (60, 160)], STYLE["grandma"]["top"]),
                                      arm([(132, 118), (148, 150), (140, 160)], STYLE["grandma"]["top"]),
                                      props_front=box))
    # 3) 건축사: 줄자를 당겨 길이를 잼 (줄자는 PPT에서 이어 그림)
    tape = ('<rect x="20" y="132" width="34" height="34" rx="9" fill="#F3C44B" stroke="#33373D" stroke-width="3"/>'
            '<circle cx="37" cy="149" r="8" fill="#FFFFFF" stroke="#33373D" stroke-width="2"/>'
            '<rect x="54" y="140" width="156" height="9" fill="#F7DC6F" stroke="#33373D" stroke-width="2"/>')
    for i in range(14):
        tape += f'<line x1="{62+i*11}" y1="140" x2="{62+i*11}" y2="{146 if i%2 else 149}" stroke="#33373D" stroke-width="1.5"/>'
    files["architect_tape"] = svg(person("architect",
                                         arm([(70, 120), (50, 140), (38, 150)], STYLE["architect"]["top"]),
                                         arm([(132, 118), (168, 134), (200, 144)], STYLE["architect"]["top"]),
                                         props_back=tape, tilt=4, look=3), w=230, x0=-12)
    # 4) 할아버지: 상자 속 옛 서류를 돋보기로 확인
    docs_box = ('<path d="M120,226 L200,226 L196,280 L124,280 Z" fill="#D9A866" stroke="#33373D" stroke-width="3"/>'
                + paper(130, 200, 30, 36, -10) + paper(156, 196, 30, 38, 8)
                + '<rect x="146" y="212" width="26" height="20" fill="#DCEBF7" stroke="#33373D" stroke-width="2"/>')
    mag = ('<line x1="156" y1="156" x2="176" y2="176" stroke="#33373D" stroke-width="8" stroke-linecap="round"/>'
           '<circle cx="146" cy="146" r="17" fill="#DCEBF7" fill-opacity="0.7" stroke="#33373D" stroke-width="4"/>')
    files["grandpa_magnifier"] = svg(person("grandpa",
                                            arm([(70, 120), (54, 156), (78, 168)], STYLE["grandpa"]["top"]),
                                            arm([(130, 120), (152, 150), (170, 168)], STYLE["grandpa"]["top"]),
                                            props_back=docs_box,
                                            props_front=paper(60, 150, 36, 44, -8, 4) + mag, tilt=6, look=4), w=240, x0=-10)
    # 5) 건축사: 제도판에서 도면 작성
    board = ('<line x1="168" y1="190" x2="158" y2="276" stroke="#33373D" stroke-width="5"/>'
             '<line x1="196" y1="190" x2="206" y2="276" stroke="#33373D" stroke-width="5"/>'
             '<g transform="rotate(-18 176 160)"><rect x="128" y="132" width="104" height="66" rx="3" fill="#FFFFFF" stroke="#33373D" stroke-width="3"/>'
             '<rect x="140" y="142" width="44" height="36" fill="none" stroke="#2F6DB5" stroke-width="2.5"/>'
             '<line x1="162" y1="142" x2="162" y2="178" stroke="#2F6DB5" stroke-width="2"/>'
             '<rect x="190" y="150" width="30" height="28" fill="none" stroke="#2F6DB5" stroke-width="2.5"/></g>')
    pencil = '<line x1="160" y1="150" x2="176" y2="132" stroke="#E8A33D" stroke-width="5" stroke-linecap="round"/>'
    files["architect_drawing"] = svg(person("architect",
                                            arm([(70, 120), (60, 160), (76, 176)], STYLE["architect"]["top"]),
                                            arm([(132, 118), (148, 146), (160, 150)], STYLE["architect"]["top"]),
                                            props_back=board, props_front=pencil, tilt=5, look=4), w=250, x0=-10)
    # 6) 할머니: 서류 묶음을 건넴
    folder = ('<g transform="rotate(-6 186 136)"><rect x="160" y="112" width="56" height="44" rx="3" fill="#7FB3D5" stroke="#33373D" stroke-width="3"/>'
              '<rect x="166" y="104" width="44" height="40" fill="#FFFFFF" stroke="#33373D" stroke-width="2"/>'
              '<line x1="172" y1="114" x2="204" y2="114" stroke="#9AA3AD" stroke-width="2"/>'
              '<line x1="172" y1="122" x2="204" y2="122" stroke="#9AA3AD" stroke-width="2"/>'
              '<rect x="160" y="126" width="56" height="30" rx="3" fill="#7FB3D5" stroke="#33373D" stroke-width="3"/></g>')
    files["grandma_handing"] = svg(person("grandma",
                                          arm([(74, 120), (104, 146), (160, 140)], STYLE["grandma"]["top"]),
                                          arm([(130, 118), (156, 128), (176, 140)], STYLE["grandma"]["top"]),
                                          props_front=folder, tilt=3, look=4), w=240, x0=-6)
    # 7) 할아버지: 고지서 확인 (체납 장면)
    bill = paper(118, 110, 46, 58, 6, 5) + '<rect x="124" y="150" width="30" height="8" fill="#D9534F" transform="rotate(6 141 139)"/>'
    files["grandpa_bill"] = svg(person("grandpa",
                                       arm([(70, 120), (60, 160), (74, 176)], STYLE["grandpa"]["top"]),
                                       arm([(130, 120), (140, 150), (126, 150)], STYLE["grandpa"]["top"]),
                                       props_front=bill, look=4), w=230, x0=-10)

    for name, s in files.items():
        (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print("\n".join(files))


if __name__ == "__main__":
    build()
