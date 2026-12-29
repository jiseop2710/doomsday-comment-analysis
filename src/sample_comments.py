"""시험 분류용 댓글 200개를 날짜별로 고르게 무작위 추출한다 (리뷰 150, 쇼츠·유머 50).

실행: python src/sample_comments.py
"""
import csv
import random
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SIZES = {"review": 150, "shorts": 50}
START = "2026-12-16"
SEED = 20261229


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
    rng = random.Random(SEED)
    with open(DATA / "comments.csv", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["comment_at"][:10] >= START and r["text"].strip()]
    rows.sort(key=lambda r: r["comment_id"])
    with open(DATA / "video_info.csv", encoding="utf-8-sig") as f:
        channel = {r["video_id"]: r["channel"] for r in csv.DictReader(f)}
    sample = [r for g, n in SIZES.items() for r in pick([x for x in rows if x["group"] == g], n, rng)]
    rng.shuffle(sample)
    with open(DATA / "sample200.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["번호", "comment_id", "group", "channel", "comment_at", "text"])
        for n, r in enumerate(sample, 1):
            writer.writerow([n, r["comment_id"], r["group"], channel[r["video_id"]], r["comment_at"], r["text"]])
    print(f"{len(sample)}개를 뽑았다.")


if __name__ == "__main__":
    main()
