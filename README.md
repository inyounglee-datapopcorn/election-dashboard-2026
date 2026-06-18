# 2026 광역단체장 선거 대시보드

제9회 전국동시지방선거(2026.06.03) 광역단체장 결과를 보는 인터랙티브 Streamlit 대시보드.

- **데이터**: 중앙선거관리위원회(info.nec.go.kr) 공식 파싱 · 16개 광역 당선+주요 2위 후보
- **차트**: 정당별 당선 분포 · 지역별 당선격차(접전지 강조) · 현직 재선 결과 · 연령대 · 지역 상세 1·2위 비교

## 로컬 실행

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Streamlit Community Cloud 배포

1. 이 저장소를 GitHub에 푸시
2. https://share.streamlit.io → **Create app** → 이 저장소 선택
3. Main file path: `streamlit_app.py`
4. Deploy

## 분석 한계 (data-analysis-pipeline 함정 체크)

단일 선거 스냅샷이라 과거 회차 대비 '스윙'은 계산 불가. 현직 낙선은 *결과*일 뿐 인과 단정 금지. 수집 표본은 당선+주요 2위만이라 지역별 득표율 합 ≠ 100%(1위−2위 격차는 영향 없음).
