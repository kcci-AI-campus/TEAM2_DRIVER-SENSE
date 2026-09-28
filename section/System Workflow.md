# 🔄 시스템 동작 과정

```text
웹캠 영상 입력
        ↓
초기 Calibration
        ↓
운전자 얼굴 감지
        ↓
눈 / 시선 / 고개 / 하품 / 얼굴 미검출 분석
        ↓
운전자 상태 판단
        ↓
NORMAL / CAUTION / WARNING
DROWSY / DISTRACTED / NO DRIVER
        ↓
LED를 이용한 상태 표시
        ↓
위험 상태 발생
        ↓
외부 Push Button 입력
        ↓
경고 상태 및 누적값 초기화
        ↓
NORMAL 상태 복귀
```