# doomsday-comment-analysis
둠스데이 유튜브 댓글 여론 분석 프로젝트

## 관객 데이터 (KOBIS)

영화진흥위원회 통합전산망의 일별 박스오피스에서 둠스데이와 비교 영화의 개봉 후 3주 기록을 모은다. 파이썬 기본 기능만 쓰므로 따로 설치할 것은 없다.

```bash
python3 src/collect_kobis.py results/kobis_daily.csv                            # 약 5분
python3 src/audience_drop.py results/kobis_daily.csv results/audience_drop.csv  # 첫 주말과 둘째 주말 비교
```

- 출처: [KOBIS 일별 박스오피스](https://www.kobis.or.kr/kobis/business/stat/boxs/findDailyBoxOfficeList.do), 수집일은 파일의 "수집일" 칸
- 둠스데이와 듄: 파트3은 수집 전날까지의 기록만 있다. 1월 5일이 지난 뒤 다시 실행하면 3주가 채워진다.
- "그날 전체 관객수"는 그날 표에 나온 영화의 관객을 더한 값이다.

## 그래프

```bash
python3 src/make_charts.py results
```

`results/chart_daily.svg`(날짜별 부정 비율과 관객 수), `results/chart_drop.svg`(주말 관객 감소)가 만들어지고, 웹 브라우저로 열어 볼 수 있다. 같은 이름의 PNG는 이 SVG를 이미지로 저장한 것이다. 지금은 12월 28일까지의 초안이다.

![날짜별 부정 비율과 관객 수](results/chart_daily.png)
![주말 관객 감소](results/chart_drop.png)

## 듄: 파트3과 비교, 개봉 전 기대

같은 날 개봉한 듄: 파트3의 리뷰 댓글과, 두 영화 메인 예고편에 개봉 전에 달린 댓글을 같은 방식으로 모아 분류했다. 영상 목록은 `videos_dune.csv`, `videos_trailers.csv`에 있다(예고편은 영화당 메인 1개만 분석에 썼다). 듄 16개 중 가비 걸의 2분 44초짜리 영상은 쇼츠지만 영화 리뷰라서 넣었다. 빼면 듄의 부정 비율은 28.4%가 아니라 29.4%다. 댓글 원본과 분류 파일은 올리지 않는다.

```bash
python3 src/collect_comments.py videos_dune.csv dune_
python3 src/collect_comments.py videos_trailers.csv trailer_
python3 src/sample_dune.py 2026-12-28
# 분류한 뒤
python3 src/daily_ratio.py data/dune_comments.csv data/dune_sample.csv data/claude_labels_dune.csv results/dune_daily_ratio.csv
python3 src/compare_films.py results/film_compare.csv
```

- `results/film_compare.csv`: 12/16~28 전체 부정 비율과, 두 영화를 모두 다룬 채널 4곳의 비교
- `results/reservation_daily.csv`: 두 영화의 날짜별 예매율(매일 0시 무렵). KOBIS는 지난 예매율을 보여 주지 않아 KOBIS를 인용한 기사에서 옮겼다.
- `results/trailer_expectation.csv`: 개봉 전 예고편 댓글의 기대·우려 비율. 개봉 후의 긍정·부정과는 다른 지표다.

![둠스데이와 듄의 부정 비율](results/chart_compare.png)
