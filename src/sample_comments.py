"""시험 분류용 댓글을 날짜별로 고르게 무작위 추출한다.

1차 (리뷰 150, 쇼츠·유머 50): python src/sample_comments.py
2차 (1차 댓글은 빼고 리뷰 75, 쇼츠·유머 25):
    python src/sample_comments.py --review 75 --shorts 25 --seed 20261230 \
        --exclude data/sample200.csv --out data/sample100.csv
"""
import argparse
import csv
import random
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
START = "2026-12-16"


def pick(rows, size, rng):
    days = defaultdict(list)
    for row in rows:
        days[row["comment_at"][:10]].append(row)
    for pool in days.values():
        rng.shuffle(pool)
    chosen = []
    while len(chosen) < size and any(days.values()):
        order = sorted(d for d in days if days[d])
        rng.shuffle(order)
        for day in order[:size - len(chosen)]:
            chosen.append(days[day].pop())
    return chosen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--review", type=int, default=150)
    parser.add_argument("--shorts", type=int, default=50)
    parser.add_argument("--seed", type=int, default=20261229)
    parser.add_argument("--exclude", nargs="*", default=[])
    parser.add_argument("--out", default=str(DATA / "sample200.csv"))
    args = parser.parse_args()
    sizes = {"review": args.review, "shorts": args.shorts}
    seen = set()
    for path in args.exclude:
        with open(path, encoding="utf-8-sig") as f:
            seen |= {r["comment_id"] for r in csv.DictReader(f)}

    rng = random.Random(args.seed)
    with open(DATA / "comments.csv", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["comment_at"][:10] >= START and r["text"].strip()
                and r["comment_id"] not in seen]
    rows.sort(key=lambda r: r["comment_id"])
    with open(DATA / "video_info.csv", encoding="utf-8-sig") as f:
        channel = {r["video_id"]: r["channel"] for r in csv.DictReader(f)}
    sample = [r for g, n in sizes.items() for r in pick([x for x in rows if x["group"] == g], n, rng)]
    rng.shuffle(sample)
    with open(args.out, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["번호", "comment_id", "group", "channel", "comment_at", "text"])
        for n, r in enumerate(sample, 1):
            writer.writerow([n, r["comment_id"], r["group"], channel[r["video_id"]], r["comment_at"], r["text"]])
    print(f"{len(sample)}개를 뽑았다.")


if __name__ == "__main__":
    main()
