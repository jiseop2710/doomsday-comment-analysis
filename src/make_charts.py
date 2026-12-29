"""날짜별 부정 비율·관객 수 그래프와 주말 관객 감소 그래프를 SVG로 만든다.

실행: python3 src/make_charts.py results
결과: results/chart_daily.svg, results/chart_drop.svg, results/chart_compare.svg, results/chart_audience.svg, results/chart_weekend.svg, results/chart_weekend_people.svg, results/chart_weekend_slope.svg, results/chart_reservation.svg (웹 브라우저로 열어 볼 수 있다)
"""
import csv
import sys

BLUE, ORANGE = "#257de0", "#f47230"
RED = "#d92d20"  # 카드 6장의 둠스데이
INK, SUB, GRID = "#191919", "#666666", "#e6e6e6"
STYLE = (f'<style>text{{font-family:Pretendard,"Noto Sans KR","Malgun Gothic",sans-serif;font-size:14px;fill:{SUB}}}'
         f'.t{{font-size:25px;font-weight:700;fill:{INK}}}.h{{font-size:16px;font-weight:700;fill:{INK}}}'
         f'.v{{font-size:14px;font-weight:700;fill:{INK}}}.g{{paint-order:stroke;stroke:#fff;stroke-width:5px}}.k{{font-size:14px;font-weight:700;fill:{INK};paint-order:stroke;stroke:#fff;stroke-width:5px}}.n{{font-size:12.5px}}</style>')


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


def text(x, y, s, cls="", anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}">{s}</text>'


def svg(w, h, parts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{STYLE}'
            f'<rect width="{w}" height="{h}" fill="#fff"/>{"".join(parts)}</svg>')


def daily(folder):
    neg = {r["날짜"]: r for r in read(f"{folder}/daily_ratio.csv") if r["묶음"] == "review"}
    aud = [r for r in read(f"{folder}/kobis_daily.csv") if "둠스데이" in r["영화"] and r["날짜"] in neg]
    w, h, left, right = 1080, 852, 70, 30
    step = (w - left - right) / len(aud)
    cx = lambda i: left + step * (i + .5)
    p = [text(24, 44, "유튜브 부정 비율은 개봉일부터 높았고, 관객은 둘째 주말에 줄었다", "t"),
         text(24, 72, "어벤져스: 둠스데이, 2026년 12월 16일~28일. 두 그래프는 같은 날짜끼리 위아래로 맞췄다.")]
    top1, bot1, top2, bot2 = 150, 380, 470, 710
    for a, b, name in ((2, 4, "첫 주말"), (9, 11, "둘째 주말")):
        x0, x1 = cx(a) - step / 2, cx(b) + step / 2
        p.append(f'<rect x="{x0:.1f}" y="{top1 - 8}" width="{x1 - x0:.1f}" height="{bot2 - top1 + 8}" fill="#f5f5f5"/>')
        p.append(text((x0 + x1) / 2, top1 - 16, name, "", "middle"))
    p.append(text(24, 112, "리뷰 영상 댓글의 부정 비율", "h"))
    y1 = lambda v: bot1 - (bot1 - top1) * v / 100
    for v in (0, 25, 50, 75, 100):
        p.append(f'<line x1="{left}" x2="{w - right}" y1="{y1(v)}" y2="{y1(v)}" stroke="{GRID}"/>')
        p.append(text(left - 10, y1(v) + 5, f"{v}%", "", "end"))
    val = [float(neg[r["날짜"]]["부정 비율(%)"]) for r in aud]
    p.append(f'<polyline fill="none" stroke="{ORANGE}" stroke-width="2" points="'
             + " ".join(f"{cx(i):.1f},{y1(v):.1f}" for i, v in enumerate(val)) + '"/>')
    for i, v in enumerate(val):
        p.append(f'<circle cx="{cx(i):.1f}" cy="{y1(v):.1f}" r="5" fill="{ORANGE}" stroke="#fff" stroke-width="2"/>')
        p.append(text(cx(i), y1(v) + 24, f"{int(v + .5)}%", "v", "middle"))
    p.append(text(24, 432, "하루 관객 수", "h"))
    y2 = lambda v: bot2 - (bot2 - top2) * v / 800000
    for v in range(0, 800001, 200000):
        p.append(f'<line x1="{left}" x2="{w - right}" y1="{y2(v)}" y2="{y2(v)}" stroke="{GRID}"/>')
        p.append(text(left - 10, y2(v) + 5, f"{v // 10000}만" if v else "0", "", "end"))
    bw = 24
    for i, r in enumerate(aud):
        n = int(r["관객수"])
        x, y = cx(i) - bw / 2, y2(n)
        p.append(f'<path fill="{BLUE}" d="M{x:.1f},{bot2} V{y + 4:.1f} q0,-4 4,-4 h{bw - 8} q4,0 4,4 V{bot2} Z"/>')
        p.append(text(cx(i), y - 8, f"{n / 10000:.0f}만", "v", "middle"))
        p.append(text(cx(i), bot2 + 24, f'{int(r["날짜"][5:7])}/{r["날짜"][8:]}', "", "middle"))
        note = {"2026-12-16": "수·개봉", "2026-12-25": "크리스마스"}.get(r["날짜"], r["요일"])
        p.append(text(cx(i), bot2 + 43, note, "n", "middle"))
    p.append(text(24, h - 44, "부정 비율은 영화를 평가한 댓글(하루 45~215개) 기준이며 전체 관객의 의견이 아니다. 같은 시기의 변화일 뿐 원인을 뜻하지 않는다.", "n"))
    p.insert(-1, text(24, h - 66, "12/25~28에는 12/24 이후 올라온 새 영상이 섞여 부정 비율이 높아졌다. 그 전 영상만 보면 12/23~28은 77%로, 첫 주(79%)와 비슷하다.", "n"))
    p.append(text(24, h - 22, "자료: YouTube Data API(한국어 리뷰 영상 17개), 영화진흥위원회 KOBIS 일별 박스오피스. 2026-12-29 수집.", "n"))
    counts = [int(neg[r["날짜"]]["평가한 댓글 수"]) for r in aud]
    p[-2] = p[-2].replace("45~215", f"{min(counts)}~{max(counts)}")
    return svg(w, h, p)


def drop(folder):
    rows = {r["영화"]: r for r in read(f"{folder}/audience_drop.csv") if r["묶음"] in ("분석 대상", "본 비교", "연말 참고")}
    get = lambda r: (float(r["관객 변화(%)"]), float(r["토일만 변화(%)"]))
    main = [r for r in rows.values() if r["묶음"] == "분석 대상"]
    comp = sorted((r for r in rows.values() if r["묶음"] == "본 비교"), key=lambda r: get(r)[1])
    ref = [r for r in rows.values() if r["묶음"] == "연말 참고"]
    w, h, left, right = 1080, 720, 300, 70
    x = lambda v: left + (w - left - right) * (v + 60) / 70
    p = [text(24, 44, "둠스데이의 둘째 주말 토·일 관객은 비교 영화보다 더 많이 줄었다", "t"),
         text(24, 72, "첫 주말과 비교한 둘째 주말 관객 수의 변화. 왼쪽으로 갈수록 많이 줄었다.")]
    p.append(f'<circle cx="32" cy="104" r="7" fill="{ORANGE}"/>' + text(46, 109, "토·일 (기본 기준)"))
    p.append(f'<circle cx="202" cy="104" r="5" fill="#fff" stroke="#8a8a8a" stroke-width="2"/>' + text(216, 109, "금~일 (참고)"))
    top, bot = 150, 610
    for v in range(-60, 11, 10):
        p.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top}" y2="{bot}" stroke="{"#999" if v == 0 else GRID}"/>')
        p.append(text(x(v), top - 10, f"{v:+d}%" if v else "0%", "", "middle"))
    y = top + 34
    for k, r in enumerate(main + comp + ref):
        if r["묶음"] == "연말 참고":
            p.append(f'<line x1="24" x2="{w - right}" y1="{y - 32}" y2="{y - 32}" stroke="{GRID}"/>')
        a, b = get(r)
        if k == 0:
            p.append(f'<rect x="16" y="{y - 28}" width="{w - right - 6}" height="56" fill="#f5f5f5"/>')
            for v in range(-60, 11, 10):
                p.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{y - 28}" y2="{y + 28}" stroke="{"#999" if v == 0 else GRID}"/>')
        name = r["영화"].replace(" PART ONE", "").replace(": Volume 3", " 3")
        p.append(text(24, y + 1, name, "v" if k == 0 else ""))
        p.append(text(24, y + 19, r["개봉일"][:7].replace("-", ".") + " 개봉" + (", 규모가 작아 참고용" if r in ref else ""), "n"))
        p.append(f'<line x1="{x(a):.1f}" x2="{x(b):.1f}" y1="{y}" y2="{y}" stroke="#bbb" stroke-width="2"/>')
        for v, c, o in ((a, None, b), (b, ORANGE, a)):
            p.append(f'<circle cx="{x(v):.1f}" cy="{y}" r="7" fill="{c}" stroke="#fff" stroke-width="2"/>' if c else
                     f'<circle cx="{x(v):.1f}" cy="{y}" r="5" fill="#fff" stroke="#8a8a8a" stroke-width="2"/>')
            side = 1 if v > o else -1
            p.append(text(x(v) + side * 12, y + 5, f"{v:+.1f}%", ("v" if k == 0 else "k") if c else ("" if k == 0 else "g"), "start" if side > 0 else "end"))
        y += 64
    p.append(text(24, h - 66, "둘째 주말 금요일이 크리스마스여서 토·일을 기본으로 삼았다(결과를 본 뒤 바꾼 기준). 크리스마스에 관객이 몰려 토·일이 더 줄었을 수 있다.", "n"))
    p.append(text(24, h - 44, "다른 영화에도 휴일이 있다. 가디언즈 3은 첫 주말 금요일이 어린이날, 물의 길은 둘째 주말 일요일이 크리스마스였다.", "n"))
    p.append(text(24, h - 22, "자료: 영화진흥위원회 KOBIS 일별 박스오피스. 2026-12-29 수집.", "n"))
    return svg(w, h, p)


def compare(folder):
    films = [("둠스데이", "daily_ratio", "review", ORANGE), ("듄: 파트3", "dune_daily_ratio", "dune_review", BLUE)]
    w, h, left, right, top, bot = 1080, 640, 70, 130, 120, 490
    y = lambda v: bot - (bot - top) * v / 100
    p = [text(24, 44, "같은 날 개봉했지만 댓글 반응은 처음부터 크게 달랐다", "t"),
         text(24, 72, "리뷰 영상 댓글의 부정 비율, 2026년 12월 16일~28일. 옅은 띠는 표본을 뽑아 생기는 오차 범위(95%)다.")]
    for v in (0, 25, 50, 75, 100):
        p.append(f'<line x1="{left}" x2="{w - right}" y1="{y(v)}" y2="{y(v)}" stroke="{GRID}"/>')
        p.append(text(left - 10, y(v) + 5, f"{v}%", "", "end"))
    for name, file, group, color in films:
        rows = [r for r in read(f"{folder}/{file}.csv") if r["묶음"] == group]
        x = lambda i: left + (w - left - right) * (i + .5) / len(rows)
        lo, hi, mid = [], [], []
        for i, r in enumerate(rows):
            n, q = int(r["평가한 댓글 수"]), int(r["부정"]) / int(r["평가한 댓글 수"])
            c = (q + 1.92 / n) / (1 + 3.84 / n)
            e = 1.96 * (q * (1 - q) / n + .96 / n / n) ** .5 / (1 + 3.84 / n)
            lo.append(f"{x(i):.1f},{y(100 * (c - e)):.1f}")
            hi.append(f"{x(i):.1f},{y(100 * (c + e)):.1f}")
            mid.append(f"{x(i):.1f},{y(100 * q):.1f}")
        p.append(f'<polygon fill="{color}" opacity=".15" points="{" ".join(hi + lo[::-1])}"/>')
        p.append(f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{" ".join(mid)}"/>')
        for m in mid:
            a, b = m.split(",")
            p.append(f'<circle cx="{a}" cy="{b}" r="4" fill="{color}" stroke="#fff" stroke-width="2"/>')
        p.append(text(x(len(rows) - 1) + 14, y(100 * q) + 5, name, "h"))
    for i, r in enumerate(rows):
        p.append(text(x(i), bot + 24, f'{int(r["날짜"][5:7])}/{r["날짜"][8:]}', "", "middle"))
        note = {0: "개봉", 9: "크리스마스"}.get(i)
        if note:
            p.append(text(x(i), bot + 43, note, "n", "middle"))
    p.append(text(24, h - 66, "영화를 평가한 댓글만 센 값이며 전체 관객의 의견이 아니다. 두 영화의 리뷰 영상은 서로 다르고, 영상에 따라 비율이 많이 다르다.", "n"))
    p.append(text(24, h - 44, "듄은 하루 평가 댓글이 35~197개로 적어 날짜별 오르내림에는 의미를 두지 않는다.", "n"))
    p.append(text(24, h - 22, "자료: YouTube Data API(한국어 리뷰 영상 둠스데이 17개, 듄 16개). 2026-12-29 수집.", "n"))
    return svg(w, h, p)


def audience(folder):
    """카드 5장용: 두 영화의 날짜별 관객 수(가로세로 1080)."""
    rows = read(f"{folder}/kobis_daily.csv")
    films = [("둠스데이", [r for r in rows if "둠스데이" in r["영화"]], ORANGE),
             ("듄: 파트3", [r for r in rows if "듄" in r["영화"]], BLUE)]
    w, h, left, right, top, bot = 1080, 1080, 88, 24, 370, 890
    step = (w - left - right) / len(films[0][1])
    y = lambda v: bot - (bot - top) * v / 800000
    man = lambda v: f"{v / 10000:.1f}만"
    p = ["<style>text{font-size:23px}.T{font-size:48px;font-weight:800;fill:%s}.B{font-size:32px;font-weight:700;fill:%s}"
         ".V{font-size:23px;font-weight:700;fill:%s}.S{font-size:20px}</style>" % (INK, INK, INK),
         text(40, 82, "댓글 반응은 이랬지만,", "T"), text(40, 144, "관객 수는 둠스데이가 훨씬 많았다", "T")]
    days = films[0][1]
    for (name, r, color), x in zip(films, (40, 560)):
        p.append(f'<rect x="{x}" y="198" width="26" height="26" rx="4" fill="{color}"/>')
        p.append(text(x + 38, 222, f'{name} {man(int(r[-1]["누적관객수"]))} 명', "B"))
    p.append(text(40, 264, f'누적 관객, {int(days[-1]["날짜"][5:7])}월 {int(days[-1]["날짜"][8:])}일까지'))
    p.append(text(40, 334, "하루 관객 수", "V"))
    for v in range(0, 800001, 200000):
        p.append(f'<line x1="{left}" x2="{w - right}" y1="{y(v)}" y2="{y(v)}" stroke="{GRID}"/>')
        p.append(text(left - 12, y(v) + 8, f"{v // 10000}만" if v else "0", "", "end"))
    bw = 30
    for k, (name, r, color) in enumerate(films):
        best = max(range(len(r)), key=lambda i: int(r[i]["관객수"]))
        for i, d in enumerate(r):
            n = int(d["관객수"])
            x = left + step * (i + .5) + (-bw - 1 if k == 0 else 1)
            p.append(f'<path fill="{color}" d="M{x:.1f},{bot}V{y(n) + 4:.1f}q0,-4 4,-4h{bw - 8}q4,0 4,4V{bot}z"/>')
            if i == best and k == 0:
                p.append(text(x + bw / 2, y(n) - 12, man(n), "V", "middle"))
    for i, d in enumerate(days):
        cx = left + step * (i + .5)
        p.append(text(cx, bot + 34, f'{int(d["날짜"][5:7])}/{d["날짜"][8:]}', "", "middle"))
        note = {"12-16": "개봉", "12-25": "크리스마스", "01-01": "신정"}.get(d["날짜"][5:])
        if note:
            p.append(text(cx, bot + 64, note, "S", "middle"))
    p.append(text(40, h - 66, "개봉 초반에는 평이 나오기 전에 예매한 관객도 섞여 있다.", "S"))
    p.append(text(40, h - 34, "자료: 영화진흥위원회 KOBIS 일별 박스오피스. 2026-12-29 수집.", "S"))
    return svg(w, h, p)


def weekend_base(folder):
    """카드 6장 그래프 3종이 함께 쓰는 자료, 제목, 아래 설명(가로세로 1080)."""
    pick = [r for r in read(f"{folder}/audience_drop.csv") if r["묶음"] in ("분석 대상", "본 비교", "연말 참고")]
    left = lambda r: 100 + float(r["토일만 변화(%)"])
    pick.sort(key=left)
    short = {"가디언즈 오브 갤럭시: Volume 3": "가디언즈 오브 갤럭시 3", "미션 임파서블: 데드 레코닝 PART ONE": "미션 임파서블: 데드 레코닝"}
    films = [(short.get(r["영화"], r["영화"]), left(r), RED if "둠스데이" in r["영화"] else BLUE if "듄" in r["영화"] else "#a8a8a8") for r in pick]
    w, h = 1080, 1080
    p = ["<style>text{font-size:23px}.T{font-size:56px;font-weight:800;fill:%s}.B{font-size:26px;fill:%s}.H{font-size:28px;font-weight:700;fill:%s}"
         ".R{font-size:44px;font-weight:800;fill:%s}.S{font-size:20px}</style>" % (INK, INK, INK, INK),
         text(40, 88, "둠스데이, 일주일 만에", "T"), text(40, 158, "주말 관객 반토막", "T"),
         text(40, 218, "첫 주말(토·일) 관객이 100명이었다면, 둘째 주말(토·일)에는 몇 명?", "B")]
    d = {r["영화"]: -float(r["관객 변화(%)"]) for r in pick}
    me = next(v for k, v in d.items() if "둠스데이" in k)
    five = [-float(r["관객 변화(%)"]) for r in pick if r["묶음"] == "본 비교"]
    foot = [text(40, h - 124, "둠스데이와 듄은 둘째 금요일이 크리스마스라 토·일만 비교했다. 이 기준은 결과를 본 뒤에 바꿨다.", "S"),
            text(40, h - 94, f"금요일까지 넣으면 둠스데이는 {me:.1f}% 줄어, 비교 영화 5편의 범위({min(five):.1f}~{max(five):.1f}% 감소) 안에 든다.", "S"),
            text(40, h - 64, "영화마다 개봉 시기와 연휴가 달라 조건이 완전히 같지는 않다.", "S"),
            text(40, h - 34, "자료: 영화진흥위원회 KOBIS 일별 박스오피스. 2026-12-29 수집.", "S")]
    return films, w, h, p, foot


def weekend(folder):
    """카드 6장 A안: 막대."""
    films, w, h, p, foot = weekend_base(folder)
    top, row, full = 290, 90, 880
    for i, (name, v, color) in enumerate(films):
        y, me = top + row * i, color == RED
        name += " (같은 날 개봉)" if color == BLUE else ""
        p.append(text(40, y, name, "H" if color in (RED, BLUE) else "B"))
        p.append(f'<rect x="40" y="{y + 14}" width="{full}" height="34" rx="4" fill="#f0f0f0"/>')
        p.append(f'<path fill="{color}" d="M40,{y + 14}h{full * v / 100 - 4:.1f}q4,0 4,4v26q0,4 -4,4H40z"/>')
        p.append(text(w - 40, y + (46 if me else 41), f"{v:.0f}명", "R" if me else "H", "end"))
    return svg(w, h, p + foot)


def weekend_people(folder):
    """카드 6장 B안: 사람 그림 10개(1개 = 10%) 중 남은 만큼 색칠."""
    films, w, h, p, foot = weekend_base(folder)
    p[-1] = text(40, 218, "첫 주말(토·일) 관객을 100%로 보면, 둘째 주말(토·일) 관객은?", "B")
    top, row, x0, step = 296, 88, 372, 55
    person = "M22,0a10,10 0 1,0 .01,0zM12,23h20a10,10 0 0 1 10,10v21a6,6 0 0 1 -6,6h-28a6,6 0 0 1 -6,-6v-21a10,10 0 0 1 10,-10z"
    p.append(text(40, 258, "사람 그림 하나가 10%다. 색칠한 만큼이 둘째 주말 관객이다.", "S"))
    for i, (name, v, color) in enumerate(films):
        y, me = top + row * i, color == RED
        if color == BLUE:
            p += [text(40, y + 30, name, "H"), text(40, y + 58, "같은 날 개봉", "S")]
        else:
            p.append(text(40, y + 40, name, "H" if me else "B"))
        shape = "".join(f'<path transform="translate({x0 + step * k},{y})" d="{person}"/>' for k in range(10))
        # 사람 하나의 몸통 너비(2~42) 안에서 비율만큼 잘라 칠한다
        k, part = divmod(v, 10)
        edge = x0 + step * k + 2 + 40 * part / 10
        p.append(f'<clipPath id="c{i}"><rect x="{x0}" y="{y - 2}" width="{edge - x0:.1f}" height="66"/></clipPath>')
        p.append(f'<g fill="#e6e6e6">{shape}</g><g fill="{color}" clip-path="url(#c{i})">{shape}</g>')
        p.append(text(w - 40, y + (47 if me else 41), f"{v:.0f}%", "R" if me else "H", "end"))
    return svg(w, h, p + foot)


def weekend_slope(folder):
    """카드 6장 C안: 첫 주말에서 둘째 주말로 이어지는 선."""
    films, w, h, p, foot = weekend_base(folder)
    x0, x1, top, bot = 130, 600, 312, 872
    y = lambda v: bot - (bot - top) * v / 100
    p += [text(x0, 276, "첫 주말", "H", "middle"), text(x1, 276, "둘째 주말", "H", "middle")]
    for x in (x0, x1):
        p.append(f'<line x1="{x}" x2="{x}" y1="{top}" y2="{bot}" stroke="{GRID}" stroke-width="2"/>')
    p.append(f'<line x1="{x0}" x2="{x1}" y1="{bot}" y2="{bot}" stroke="{GRID}" stroke-width="2"/>')
    p.append(f'<line x1="{x0}" x2="{x1}" y1="{y(50)}" y2="{y(50)}" stroke="#8a8a8a" stroke-width="2" stroke-dasharray="8 7"/>')
    p += [text(x0 - 18, top + 9, "100명", "H", "end"), text(x0 - 18, y(50) + 8, "절반", "", "end"), text(x0 - 18, bot + 8, "0명", "", "end")]
    label = [y(v) - (10 if c == BLUE else 0) for _, v, c in films]
    for k in range(len(films) - 1):  # 붙어 있는 두 이름표는 위아래로 벌린다
        if y(films[k][1]) - y(films[k + 1][1]) < 36:
            mid = (y(films[k][1]) + y(films[k + 1][1])) / 2
            label[k], label[k + 1] = mid + 18, mid - 18
    order = sorted(zip(films, label), key=lambda f: (f[0][2] == RED, f[0][2] == BLUE))
    for (name, v, color), ly in order:
        me, bold = color == RED, color in (RED, BLUE)
        p.append(f'<line x1="{x0}" y1="{top}" x2="{x1}" y2="{y(v):.1f}" stroke="{color}" stroke-width="{10 if me else 6 if bold else 3}" stroke-linecap="round"/>')
        p.append(f'<circle cx="{x1}" cy="{y(v):.1f}" r="{13 if me else 9 if bold else 7}" fill="{color}" stroke="#fff" stroke-width="3"/>')
        p.append(text(x1 + 26, ly + (15 if me else 9), f"{v:.0f}명", "R" if me else "H"))
        p.append(text(x1 + (132 if me else 96), ly + (11 if me else 9), name, "H" if bold else "B"))
        if color == BLUE:
            p.append(text(x1 + 210, ly + 9, "(같은 날 개봉)", "S"))
    p.append(f'<circle cx="{x0}" cy="{top}" r="10" fill="{INK}" stroke="#fff" stroke-width="3"/>')
    return svg(w, h, p + foot)


def reservation(folder):
    """카드 7장용: 두 영화의 날짜별 예매율(가로세로 1080)."""
    rows = [r for r in read(f"{folder}/reservation_daily.csv") if r["기준 시각"][11:13] == "00"]
    films = [("둠스데이", [r for r in rows if "둠스데이" in r["영화"]], ORANGE, (46, 44)),
             ("듄: 파트3", [r for r in rows if "듄" in r["영화"]], BLUE, (44, -24))]
    days = films[0][1]
    w, h, left, right, top, bot = 1080, 1080, 88, 40, 340, 880
    x = lambda i: left + (w - left - right) * (i + .5) / len(days)
    y = lambda v: bot - (bot - top) * v / 80
    val = [[float(r["예매율(%)"]) for r in f[1]] for f in films]
    cross = next(i for i in range(len(days)) if val[1][i] > val[0][i])
    p = ["<style>text{font-size:23px}.T{font-size:48px;font-weight:800;fill:%s}.B{font-size:32px;font-weight:700;fill:%s}"
         ".V{font-size:26px;font-weight:700;fill:%s;paint-order:stroke;stroke:#fff;stroke-width:6px}.S{font-size:20px}</style>" % (INK, INK, INK),
         text(40, 82, f"그리고 {cross}일 만에,", "T"), text(40, 144, "예매율이 뒤집혔다", "T")]
    for (name, _, color, _), a in zip(films, (40, 300)):
        p.append(f'<rect x="{a}" y="198" width="26" height="26" rx="4" fill="{color}"/>')
        p.append(text(a + 38, 222, name, "B"))
    p.append(text(40, 268, "전체 예매 중 두 영화의 비율, 매일 0시 무렵"))
    p.append(f'<line x1="{x(cross):.1f}" x2="{x(cross):.1f}" y1="{top}" y2="{y(val[1][cross]) - 60:.1f}" stroke="{SUB}" stroke-width="2" stroke-dasharray="6 6"/>')
    p.append(text(x(cross), top - 14, "듄이 앞선 날", "V", "middle"))
    for v in range(0, 81, 20):
        p.append(f'<line x1="{left}" x2="{w - right}" y1="{y(v)}" y2="{y(v)}" stroke="{GRID}"/>')
        p.append(text(left - 12, y(v) + 8, f"{v}%", "", "end"))
    for (_, _, color, _), q in zip(films, val):
        p.append(f'<polyline fill="none" stroke="{color}" stroke-width="5" stroke-linejoin="round" points="'
                 + " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(q)) + '"/>')
        for i, v in enumerate(q):
            p.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="8" fill="{color}" stroke="#fff" stroke-width="3"/>')
    for (_, _, _, off), q in zip(films, val):
        for i, dy in zip((0, cross), off):
            p.append(text(x(i), y(q[i]) + dy, f"{q[i]:.1f}%", "V", "middle"))
    for i, d in enumerate(days):
        p.append(text(x(i), bot + 34, f'{int(d["기준 시각"][5:7])}/{d["기준 시각"][8:10]}', "", "middle"))
        note = {"12-16": "개봉", "12-25": "크리스마스", "01-01": "신정"}.get(d["기준 시각"][5:10])
        if note:
            p.append(text(x(i), bot + 64, note, "S", "middle"))
    p.append(text(40, h - 94, "예매율은 앞으로 볼 표 가운데 비중이다. 하루 관객 수는 12월 28일까지 매일 둠스데이가 더 많았다.", "S"))
    p.append(text(40, h - 64, "두 영화 모두 예매 관객이 줄었고, 둠스데이가 더 많이 줄면서 순위가 바뀌었다.", "S"))
    p.append(text(40, h - 34, "자료: KOBIS 예매 자료를 인용한 이코노믹리뷰 기사. 2026-12-29 확인.", "S"))
    return svg(w, h, p)


if __name__ == "__main__":
    out = sys.argv[1]
    for name, fn in (("chart_daily", daily), ("chart_drop", drop), ("chart_compare", compare),
                     ("chart_audience", audience), ("chart_weekend", weekend),
                     ("chart_weekend_people", weekend_people), ("chart_weekend_slope", weekend_slope), ("chart_reservation", reservation)):
        with open(f"{out}/{name}.svg", "w", encoding="utf-8") as f:
            f.write(fn(out))
