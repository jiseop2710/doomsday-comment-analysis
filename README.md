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
