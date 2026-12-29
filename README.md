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
