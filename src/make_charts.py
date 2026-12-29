"""날짜별 부정 비율·관객 수 그래프와 주말 관객 감소 그래프를 SVG로 만든다.

실행: python3 src/make_charts.py results
결과: results/chart_daily.svg, results/chart_drop.svg, results/chart_compare.svg (웹 브라우저로 열어 볼 수 있다)
"""
import csv
import sys

BLUE, ORANGE = "#257de0", "#f47230"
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
    p.append(text(24, h - 44, "듄은 하루 평가 댓글이 31~197개로 적어 날짜별 오르내림에는 의미를 두지 않는다.", "n"))
    p.append(text(24, h - 22, "자료: YouTube Data API(한국어 리뷰 영상 둠스데이 17개, 듄 15개). 2026-12-29 수집.", "n"))
    return svg(w, h, p)


if __name__ == "__main__":
    out = sys.argv[1]
    for name, fn in (("chart_daily", daily), ("chart_drop", drop), ("chart_compare", compare)):
        with open(f"{out}/{name}.svg", "w", encoding="utf-8") as f:
            f.write(fn(out))
