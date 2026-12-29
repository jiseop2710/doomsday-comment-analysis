"""날짜별 부정 비율을 계산한다. 댓글 내용은 출력하지 않는다.

실행: python3 src/daily_ratio.py data/comments.csv data/main_sample.csv \
        data/claude_labels_main.csv results/daily_ratio.csv

- 부정 비율 = 부정 / (긍정 + 부정 + 애매). "무관"은 뺀다.
- 가중 부정 비율의 가중치 = log(1 + 추천 수) + 1. 추천 수는 수집한 날의 누적값이다.
- 오차 범위는 Wilson 95% 구간. 그날 댓글 중 많이 뽑았을수록 좁아지도록 유한모집단 보정을 넣었다.
  표본을 뽑은 데서 생기는 오차만 담고, 분류가 틀렸을 가능성은 담지 않는다.
"""
import csv
import math
import os
import sys
from collections import Counter, defaultdict


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def wilson(k, n, sampled, total, z=1.96):
    fpc = (total - sampled) / (total - 1) if total > 1 else 0
    if fpc <= 0:
        return k / n, k / n
    m = n / fpc  # 보정한 표본 수
    p = k / n
    d = 1 + z * z / m
    c = (p + z * z / (2 * m)) / d
    h = z * math.sqrt(p * (1 - p) / m + z * z / (4 * m * m)) / d
    return c - h, c + h


def main():
    comments, sample, labels, out = sys.argv[1:5]
    total = Counter()
    for r in read(comments):
        if r["text"].strip():
            total[(r["group"], r["comment_at"][:10])] += 1
    lab = {r["comment_id"]: r["분류"] for r in read(labels)}
    rows = defaultdict(list)
    for r in read(sample):
        w = math.log(1 + int(r["like_count"])) + 1
        rows[(r["group"], r["comment_at"][:10])].append((lab[r["comment_id"]], w))

    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["묶음", "날짜", "그날 댓글 수", "뽑은 수", "긍정", "부정", "애매", "무관",
                     "평가한 댓글 수", "부정 비율(%)", "하한(%)", "상한(%)",
                     "추천 가중 부정 비율(%)", "긍정 비율(%)"])
        for g, d in sorted(rows):
            x = rows[(g, d)]
            c = Counter(v for v, _ in x)
            n = len(x) - c["무관"]
            lo, hi = wilson(c["부정"], n, len(x), total[(g, d)])
            wn = sum(w for v, w in x if v == "부정")
            wa = sum(w for v, w in x if v != "무관")
            row = [g, d, total[(g, d)], len(x), c["긍정"], c["부정"], c["애매"], c["무관"], n,
                   *(round(100 * v, 1) for v in (c["부정"] / n, lo, hi, wn / wa, c["긍정"] / n))]
            wr.writerow(row)
            print(*row, sep="\t")


if __name__ == "__main__":
    main()
