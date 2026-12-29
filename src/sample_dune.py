"""듄: 파트3 리뷰 댓글(날짜마다 최대 300개)과 두 영화 메인 예고편의 개봉 전 댓글(300개씩)을 뽑는다.

예고편 댓글은 한글이 들어 있고 2026-12-16 전에 달린 것만 쓴다.
실행: python3 src/sample_dune.py 2026-12-28
"""
import csv
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
OPEN = "2026-12-16"
MAIN = {"Oae1ZnQ15gQ", "_9F2bDoimVM"}
SEED = 20261231


def read(name):
    with open(DATA / name, encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f) if r["text"].strip()]


def save(name, rows):
    with open(DATA / name, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["번호", *rows[0]])
        w.writeheader()
        w.writerows({"번호": n, **r} for n, r in enumerate(rows, 1))
    print(name, len(rows))


def pick(rows, key, cap, rng):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    out = []
    for k in sorted(groups):
        g = sorted(groups[k], key=lambda r: r["comment_id"])
        out += rng.sample(g, min(cap, len(g)))
    rng.shuffle(out)
    return out


def main(end):
    rng = random.Random(SEED)
    review = [r for r in read("dune_comments.csv") if OPEN <= r["comment_at"][:10] <= end]
    save("dune_sample.csv", pick(review, lambda r: r["comment_at"][:10], 300, rng))
    pre = [r for r in read("trailer_comments.csv")
           if r["video_id"] in MAIN and r["comment_at"] < OPEN and re.search("[가-힣]", r["text"])]
    save("trailer_sample.csv", pick(pre, lambda r: r["group"], 300, rng))


if __name__ == "__main__":
    main(sys.argv[1])
