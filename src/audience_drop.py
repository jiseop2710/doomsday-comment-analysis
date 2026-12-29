"""첫 주말(금~일)과 둘째 주말의 관객 수를 영화별로 비교한다.

실행: python3 src/audience_drop.py results/kobis_daily.csv results/audience_drop.csv
"""
import csv
import sys
from collections import defaultdict


def pct(a, b):
    return round(100 * (b / a - 1), 1)


def day_change(rows):
    """공휴일이 낀 요일을 떼어 볼 수 있게 같은 요일끼리 비교한다."""
    n = {d: [int(r["관객수"]) for r in rows if r["요일"] == d][:2] for d in "금토일월"}
    sat_sun = pct(n["토"][0] + n["일"][0], n["토"][1] + n["일"][1])
    return [pct(*n["금"]), pct(*n["토"]), pct(*n["일"]), sat_sun, pct(*n["월"])]


def main(src, dst):
    films = defaultdict(list)
    for r in csv.DictReader(open(src, encoding="utf-8-sig")):
        films[(r["묶음"], r["영화"], r["개봉일"])].append(r)
    head = ["묶음", "영화", "개봉일", "첫 주말 관객", "둘째 주말 관객", "관객 변화(%)",
            "첫 주말 상영횟수", "둘째 주말 상영횟수", "상영횟수 변화(%)",
            "첫 주말 회당 관객", "둘째 주말 회당 관객", "회당 관객 변화(%)",
            "1주차 관객", "2주차 관객", "2주차 수집 일수", "같은 날끼리 1→2주차 변화(%)", "그날 전체 관객 첫→둘째 주말 변화(%)",
            "금 변화(%)", "토 변화(%)", "일 변화(%)", "토일만 변화(%)", "다음 월 변화(%)"]
    out = []
    for key, rows in films.items():
        rows.sort(key=lambda r: r["날짜"])
        wk = []
        for day in ("금", "토", "일"):
            wk.append([r for r in rows if r["요일"] == day][:2])
        s = lambda i, col: sum(int(d[i][col]) for d in wk)
        a1, a2, n1, n2 = s(0, "관객수"), s(1, "관객수"), s(0, "상영횟수"), s(1, "상영횟수")
        w1, w2 = rows[:7], rows[7:14]
        aud = lambda rs: sum(int(r["관객수"]) for r in rs)
        out.append([*key, a1, a2, pct(a1, a2), n1, n2, pct(n1, n2), round(a1 / n1, 1), round(a2 / n2, 1),
                    pct(a1 / n1, a2 / n2), aud(w1), aud(w2), len(w2), pct(aud(w1[:len(w2)]), aud(w2)),
                    pct(s(0, "그날 전체 관객수"), s(1, "그날 전체 관객수")),
                    *day_change(rows)])
    with open(dst, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(out)
    for r in out:
        print(*r, sep=" | ")


if __name__ == "__main__":
    main(*sys.argv[1:3])
