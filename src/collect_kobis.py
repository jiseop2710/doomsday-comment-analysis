"""KOBIS 일별 박스오피스에서 둠스데이와 비교 영화의 개봉 후 3주 기록을 모은다.

실행: python3 src/collect_kobis.py results/kobis_daily.csv
출처: https://www.kobis.or.kr/kobis/business/stat/boxs/findDailyBoxOfficeList.do
로그인이나 API 키는 필요 없다. 한 번에 일주일까지만 조회되므로 주 단위로 나눠 부른다.
"""
import csv
import datetime as dt
import html
import http.cookiejar
import re
import sys
import time
import urllib.parse
import urllib.request

URL = "https://www.kobis.or.kr/kobis/business/stat/boxs/findDailyBoxOfficeList.do"
DAYS = 21

# (묶음, 영화, 개봉일, KOBIS 영화명에 들어가는 말)
FILMS = [
    ("분석 대상", "어벤져스: 둠스데이", "2026-12-16", "둠스데이"),
    ("본 비교", "스파이더맨: 브랜드 뉴 데이", "2026-07-29", "브랜드 뉴 데이"),
    ("본 비교", "아바타: 물의 길", "2022-12-14", "물의 길"),
    ("본 비교", "아바타: 불과 재", "2025-12-17", "불과 재"),
    ("본 비교", "가디언즈 오브 갤럭시: Volume 3", "2023-05-03", "가디언즈 오브 갤럭시"),
    ("본 비교", "미션 임파서블: 데드 레코닝 PART ONE", "2023-07-12", "데드 레코닝"),
    ("참고 비교", "범죄도시4", "2024-04-24", "범죄도시4"),
    ("참고 비교", "범죄도시3", "2023-05-31", "범죄도시3"),
    ("참고 비교", "베테랑2", "2024-09-13", "베테랑2"),
    ("참고 비교", "노량: 죽음의 바다", "2023-12-20", "노량"),
    ("참고 비교", "인사이드 아웃 2", "2024-06-12", "인사이드 아웃 2"),
    ("참고 비교", "주토피아 2", "2025-11-26", "주토피아 2"),
    ("참고 비교", "극장판 귀멸의 칼날: 무한성편", "2025-08-22", "무한성편"),
    ("참고 비교", "모아나 2", "2024-11-27", "모아나 2"),
    ("연말 참고", "듄: 파트3", "2026-12-16", "듄"),
]


def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def num(s):
    return int(s.split()[0].replace(",", ""))


class Kobis:
    def __init__(self):
        jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
        page = self.op.open(URL, timeout=60).read().decode("utf-8")
        self.token = re.search(r'CSRFToken" value="([^"]+)"', page).group(1)

    def week(self, start, end):
        """날짜별 표를 {날짜: [행, ...]}로 돌려준다."""
        data = urllib.parse.urlencode({
            "CSRFToken": self.token, "loadEnd": "0", "searchType": "search",
            "sSearchFrom": start, "sSearchTo": end,
            "sMultiMovieYn": "", "sRepNationCd": "", "sWideAreaCd": "",
        }).encode()
        page = self.op.open(URL, data, timeout=90).read().decode("utf-8")
        return parse(page)


def parse(page):
    out = {}
    for m in re.finditer(r"<tbody[^>]*>(.*?)</tbody>", page, re.S):
        before = strip(page[max(0, m.start() - 6000):m.start()])
        days = re.findall(r"(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일", before)
        if not days:
            continue
        day = "%04d-%02d-%02d" % tuple(map(int, days[-1]))
        rows = out.setdefault(day, [])
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(1), re.S):
            td = [strip(x) for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
            if len(td) >= 12:
                rows.append(td)
    return out


def main(path):
    today = dt.date.today()
    kobis = Kobis()
    cache, result = {}, []
    for group, name, opened, key in FILMS:
        d0 = dt.date.fromisoformat(opened)
        for w in range(0, DAYS, 7):
            a = d0 + dt.timedelta(w)
            b = min(a + dt.timedelta(6), today - dt.timedelta(1))
            if a > b:
                continue
            k = (str(a), str(b))
            if k not in cache:
                cache[k] = kobis.week(*k)
                time.sleep(1.5)
            for i in range((b - a).days + 1):
                day = str(a + dt.timedelta(i))
                rows = cache[k].get(day, [])
                hit = [r for r in rows if key in r[1] and r[2] == opened]
                if len(hit) != 1:
                    print("확인 필요:", name, day, "행", len(rows), "일치", [r[1] for r in hit])
                    continue
                r = hit[0]
                result.append([group, name, opened, day, w + i + 1,
                               "월화수목금토일"[dt.date.fromisoformat(day).weekday()],
                               num(r[0]), num(r[7]), num(r[9]), num(r[10]), num(r[11]),
                               sum(num(x[7]) for x in rows), len(rows), str(today)])
        print(name, sum(1 for r in result if r[1] == name), "일")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["묶음", "영화", "개봉일", "날짜", "개봉 후 일수", "요일", "순위", "관객수",
                    "누적관객수", "스크린수", "상영횟수", "그날 전체 관객수", "그날 표의 영화 수", "수집일"])
        w.writerows(result)


if __name__ == "__main__":
    main(sys.argv[1])
