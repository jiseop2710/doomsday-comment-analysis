"""둠스데이와 듄: 파트3 리뷰 댓글의 부정 비율을 비교한다(12/16~28 전체, 두 영화를 모두 다룬 채널).

날짜마다 뽑은 비율이 달라, 그날 댓글 수 / 그날 뽑은 수를 곱해 전체 비율을 되돌린다.
범위는 영상을 다시 뽑는 부트스트랩 95% 구간으로, 어떤 영상을 골랐는지에 따라 흔들리는 정도다.
실행: python3 src/compare_films.py results/film_compare.csv
"""
import csv
import random
import sys
from collections import Counter, defaultdict

FILMS = [("둠스데이", "comments", "main_sample", "claude_labels_main", "video_info", "review"),
         ("듄: 파트3", "dune_comments", "dune_sample", "claude_labels_dune", "dune_video_info", "dune_review")]


def read(name):
    with open(f"data/{name}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load(comments, sample, labels, info, group):
    day = lambda r: r["comment_at"][:10]
    total = Counter(day(r) for r in read(comments) if r["group"] == group and r["text"].strip())
    s = [r for r in read(sample) if r["group"] == group]
    took = Counter(map(day, s))
    lab = {r["comment_id"]: r["분류"] for r in read(labels)}
    ch = {r["video_id"]: r["channel"] for r in read(info)}
    return [(ch[r["video_id"]], lab[r["comment_id"]], total[day(r)] / took[day(r)]) for r in s
            if lab[r["comment_id"]] != "무관"]


def share(rows, kind):
    return 100 * sum(w for _, v, w in rows if v == kind) / sum(w for *_, w in rows)


def spread(rows, times=2000):
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append(r)
    groups, rng = list(by.values()), random.Random(1)
    v = sorted(share(sum(rng.choices(groups, k=len(groups)), []), "부정") for _ in range(times))
    return v[int(.025 * times)], v[int(.975 * times)]


data = {f[0]: load(*f[1:]) for f in FILMS}
common = set.intersection(*({r[0] for r in d} for d in data.values()))
out = []
for film, d in data.items():
    out.append([film, "전체", len(d), share(d, "부정"), *spread(d), share(d, "긍정")])
    for c in sorted(common):
        x = [r for r in d if r[0] == c]
        out.append([film, c, len(x), share(x, "부정"), "", "", share(x, "긍정")])
with open(sys.argv[1], "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["영화", "채널", "평가한 댓글 수", "부정 비율(%)", "하한(%)", "상한(%)", "긍정 비율(%)"])
    for r in out:
        w.writerow([round(v, 1) if isinstance(v, float) else v for v in r])
        print(*[round(v, 1) if isinstance(v, float) else v for v in r], sep="\t")
