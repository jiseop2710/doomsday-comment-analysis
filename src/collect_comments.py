"""videos.csv에 적힌 영상의 댓글을 모아 data/comments.csv로 저장한다.

- 댓글(원댓글)만 모은다. 답글은 개수만 저장한다.
- 작성자 이름은 저장하지 않는다.
- 추천 수(like_count)는 수집한 날의 누적값이다.

실행: YOUTUBE_API_KEY 환경 변수를 설정한 뒤  python src/collect_comments.py
다른 영상 목록을 쓸 때: python src/collect_comments.py videos_dune.csv dune_
  -> data/dune_comments.csv, data/dune_video_info.csv 로 따로 저장한다.
이미 있는 파일은 덮어쓰지 않고 멈춘다. 다시 모으려면 기존 파일을 먼저 옮긴다.
"""
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://youtube.googleapis.com/youtube/v3/"
KST = timezone(timedelta(hours=9))


def call(resource, **params):
    request = urllib.request.Request(API + resource + "?" + urllib.parse.urlencode(params))
    key = os.environ.get("YOUTUBE_API_KEY")
    if key:
        request.add_header("X-Goog-Api-Key", key)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code < 500 or attempt == 3:
                raise RuntimeError(f"{resource} {error.code}: {error.read()[:300]}") from error
        except urllib.error.URLError:
            if attempt == 3:
                raise
        time.sleep(2 ** attempt)


def to_kst(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(KST).isoformat()


def fetch_comments(video, uploaded, collected):
    rows, token = [], None
    while True:
        params = dict(part="snippet", videoId=video["video_id"], maxResults=100,
                      order="time", textFormat="plainText")
        if token:
            params["pageToken"] = token
        page = call("commentThreads", **params)
        for item in page.get("items", []):
            top = item["snippet"]["topLevelComment"]
            s = top["snippet"]
            rows.append(dict(
                comment_id=top["id"], video_id=video["video_id"], group=video["group"],
                video_uploaded_at=uploaded, comment_at=to_kst(s["publishedAt"]),
                updated_at=to_kst(s["updatedAt"]), text=s["textDisplay"],
                like_count=s["likeCount"], reply_count=item["snippet"]["totalReplyCount"],
                collected_at=collected))
        token = page.get("nextPageToken")
        if not token:
            return rows


def save(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "videos.csv"
    prefix = sys.argv[2] if len(sys.argv) > 2 else ""
    if (ROOT / "data" / f"{prefix}comments.csv").exists():
        raise SystemExit(f"data/{prefix}comments.csv가 이미 있다. 먼저 다른 이름으로 옮긴다.")
    collected = datetime.now(KST).isoformat(timespec="seconds")
    with open(ROOT / source, encoding="utf-8") as f:
        videos = list(csv.DictReader(f))
    info = {i["id"]: i for i in call("videos", part="snippet,statistics,contentDetails",
                                     id=",".join(v["video_id"] for v in videos))["items"]}
    missing = [v["video_id"] for v in videos if v["video_id"] not in info]
    if missing:
        raise SystemExit(f"찾을 수 없는 영상: {missing}")

    def job(v):
        return fetch_comments(v, to_kst(info[v["video_id"]]["snippet"]["publishedAt"]), collected)

    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(job, videos))
    rows = {r["comment_id"]: r for result in results for r in result}

    (ROOT / "data").mkdir(exist_ok=True)
    save(ROOT / "data" / f"{prefix}comments.csv", list(rows.values()))
    save(ROOT / "data" / f"{prefix}video_info.csv", [dict(
        **v, title=info[v["video_id"]]["snippet"]["title"],
        uploaded_at=to_kst(info[v["video_id"]]["snippet"]["publishedAt"]),
        duration=info[v["video_id"]]["contentDetails"]["duration"],
        view_count=info[v["video_id"]]["statistics"].get("viewCount"),
        total_comment_count=info[v["video_id"]]["statistics"].get("commentCount"),
        collected_top_level=len(result), collected_at=collected)
        for v, result in zip(videos, results)])
    print(f"댓글 {len(rows)}개를 저장했다. 수집 시각: {collected}")


if __name__ == "__main__":
    main()
