"""직접 분류한 결과와 Claude의 분류를 비교한다.

두 CSV 모두 '번호', '분류', '조롱' 열이 있어야 한다.
실행: python src/compare_labels.py data/ji_labels200.csv data/claude_labels200.csv
"""
import csv
import sys
from collections import Counter

LABELS = ["긍정", "부정", "애매", "무관"]


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return {int(r["번호"]): r for r in csv.DictReader(f)}


def score(pairs):
    """일치율과, 우연히 맞을 가능성을 뺀 일치도(코헨의 카파)."""
    n = len(pairs)
    agree = sum(a == b for a, b in pairs) / n
    left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    chance = sum(left[k] * right[k] for k in left) / n ** 2
    return agree, (agree - chance) / (1 - chance)


def main():
    a, b = read(sys.argv[1]), read(sys.argv[2])
    keys = sorted(a.keys() & b.keys())
    pairs = [(a[k]["분류"], b[k]["분류"]) for k in keys]
    print("분류 %d개: 일치율 %.1f%%, 카파 %.2f" % (len(keys), *[x * f for x, f in zip(score(pairs), (100, 1))]))
    table = Counter(pairs)
    print("행=직접, 열=Claude", *LABELS, sep="\t")
    for x in LABELS:
        print(x, *[table[x, y] for y in LABELS], sep="\t")
    for name, side in (("직접", 0), ("Claude", 1)):
        c = Counter(p[side] for p in pairs)
        rated = len(pairs) - c["무관"]
        print(f"{name} 부정 비율(무관 제외): {c['부정']}/{rated} = {c['부정'] / rated:.1%}")
    mock = [(a[k]["조롱"] == "예", b[k]["조롱"] == "예") for k in keys]
    both = sum(x and y for x, y in mock)
    print("조롱: 일치율 %.1f%%, 카파 %.2f" % tuple(x * f for x, f in zip(score(mock), (100, 1))),
          f"직접 {sum(x for x, _ in mock)}개, Claude {sum(y for _, y in mock)}개, 둘 다 {both}개")


if __name__ == "__main__":
    main()
