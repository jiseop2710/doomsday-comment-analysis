"""본 분류용 댓글을 날짜마다 무작위로 뽑는다 (리뷰 최대 300개, 쇼츠·유머 최대 100개).

분류할 때 날짜를 보고 판단하지 않도록 순서를 섞는다.
실행: python src/sample_daily.py 2026-12-16 2026-12-28 data/main_sample.csv
"""
import csv
import random
import sys
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
CAPS = {"review": 300, "shorts": 100}
SEED = 20261231


def main():
    start, end, out = sys.argv[1:4]
    groups = defaultdict(list)
    with open(DATA / "comments.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            day = r["comment_at"][:10]
            if start <= day <= end and r["text"].strip():
                groups[day, r["group"]].append(r)
    rng = random.Random(SEED)
    sample = []
    for key in sorted(groups):
        rows = sorted(groups[key], key=lambda r: r["comment_id"])
        sample += rng.sample(rows, min(CAPS[key[1]], len(rows)))
    rng.shuffle(sample)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["번호", *sample[0]])
        writer.writeheader()
        writer.writerows({"번호": n, **r} for n, r in enumerate(sample, 1))
    print(f"{len(sample)}개를 뽑았다.")


if __name__ == "__main__":
    main()
