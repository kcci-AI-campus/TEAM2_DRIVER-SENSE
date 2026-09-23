# 📅 Development Log | 개발 진행 기록

## Day 1 - 2026.09.21

### 👑 김동민

프로젝트 전체 방향 및 하드웨어 구성 설계를 진행하였습니다.

* 보유한 최소 준비물을 활용하여 구현 가능한 프로젝트 주제 선정
* 졸음운전 및 운전자 주의이탈 감지 시스템 아이디어 구체화
* 필요한 준비물 선정
* 전체 시스템 동작 알고리즘 작성
* Raspberry Pi와 Breadboard를 활용한 회로 구성 계획
* LED, Active Buzzer, Push Button의 GPIO 연결 방식 설계
* 졸음 감지 후 경고가 발생하고 운전자가 버튼을 누르면 NORMAL 상태로 돌아가는 동작 흐름 설계
* 실제 회로 및 Python 코드 연동 필요 사항 정리

### 👨‍💻 곽지균

운전자 상태 판단 프로그램의 기본 알고리즘과 코드 초안을 작성하였습니다.

* 웹캠 기반 졸음 방지 및 운전자 집중 보조 프로그램 코드 작성
* 운전자 상태 판단 시나리오 논의
* 하품 횟수 Count 및 State 변화 기능 구현
* 운전자 미검출 시 경고 기능 구현
* 고개 방향 및 눈동자 방향 좌표 분석
* Threshold 값 조정
* 고개 떨굼과 눈 감김 등 복합 행동 감지 기능 구현
* Calibration 및 행동별 Threshold 추가 조정 필요 사항 확인

### 👨‍💻 김동욱

웹캠 기반 운전자 행동 감지 기능 개발을 진행하였습니다.

* 시선 방향 감지
* 눈 깜빡임 감지
* 장시간 눈 감김 감지
* 고개 방향 감지
* 얼굴 미검출 AFK 기능 구현
* 졸음 및 주의이탈 상태 경고 기능 구현
* 사용자 정면 상태를 기준으로 측정하는 초기 Calibration 기능 추가
* Calibration 값을 이용하도록 시선 및 고개 방향 판단 방식 개선

### 🔧 김동은

프로젝트에 필요한 기능 아이디어 도출 및 테스트를 지원하였습니다.

* 운전 중 발생할 수 있는 위험 상황 약 5가지 구상
* 팀장 김동민과 기능 아이디어 통합
* 개발 담당 팀원들에게 필요한 기능 전달
* Breadboard 회로 구성 작업 참여
* 제작된 프로그램의 기능 테스트 지원

---

# 📅 Day 2 - 2026.09.22

### 👑 김동민

1일차에 계획한 하드웨어 구조를 실제 회로 형태로 구체화하였습니다.

* Raspberry Pi와 Breadboard를 이용한 실제 회로 연결 방식 설계
* LED, Push Button, Active Buzzer의 GPIO 핀 배치 구체화
* 누름버튼 단독 동작 확인을 위한 3.3V LED 점등 회로 구성
* LED의 +/− 극성 및 저항 연결 방식 확인
* Push Button과 GND 연결 방식 구체화
* 코드 없이 Push Button을 눌렀을 때 LED가 점등되는 기본 회로 구성
* Active Buzzer의 최소 동작 전압 문제 확인
* Raspberry Pi GPIO 3.3V만으로 부저를 직접 구동하기 어려운 문제 분석
* Transistor 및 별도 전원을 이용한 Buzzer 구동 회로 검토

### 👨‍💻 곽지균

프로그램의 상태 제어 및 실제 하드웨어 연동을 진행하였습니다.

* Space Bar 입력 후 Calibration이 실행되도록 수정
* `C` 키 입력 시 Calibration을 다시 수행하는 Reset 기능 확인
* 졸음 및 주의이탈 State 전이 조건 정리
* GPIO LED 출력 테스트
* 외부 Push Button 입력 테스트
* Breadboard 전원 및 GND 레일 구조 확인
* 분리된 Breadboard 전원 레일을 Jumper Wire로 연결
* GPIO Button 입력 HIGH → LOW 정상 동작 확인
* DROWSY 상태에서 Push Button 입력 시 경고 해제 기능 구현
* 버튼 입력 후 NORMAL 상태 복귀 기능 구현
* DROWSY 관련 누적 Count 초기화 기능 구현
* MJPG 방식으로 웹캠 입력을 설정하여 약 15 FPS 동작 확인
* ACK 및 Count Reset 로직 비교

### 👨‍💻 김동욱

운전자 상태 감지 프로그램과 GPIO 하드웨어 연결을 진행하였습니다.

* GPIO17, GPIO27, GPIO22를 상태 표시 LED로 설정
* GPIO23을 Push Button 입력으로 설정
* LED 및 Push Button 연동 테스트
* Push Button 입력 시 UI의 BUZZER 표시를 OFF하도록 수정
* 버튼 입력 후 상태를 NORMAL로 변경
* GPIO 라이브러리 오류 수정
* Python 파일 인코딩 문제 검토 및 수정
* 실제 Buzzer 구동 불안정 문제 검토
* Buzzer 사용 여부 및 대체 방식 검토
* 눈동자 시선 및 머리 방향 감지 정확도 개선 작업

### 🔧 김동은

개발된 운전자 상태 감지 프로그램의 전체 동작 구조를 분석하였습니다.

* 눈 깜빡임 감지 기능 분석
* 졸음 감지 기능 분석
* 시선 방향 감지 기능 분석
* 고개 방향 감지 기능 분석
* 하품 및 끄덕임 감지 기능 분석
* 운전자 미감지 기능 분석
* 각 상태별 LED 및 경고 조건 확인
* CAUTION 상태 전환 조건 분석
* WARNING 상태 전환 조건 분석
* DROWSY 상태 전환 조건 분석
* DISTRACTED 상태 전환 조건 분석
* NO DRIVER 상태 전환 조건 분석
* Breadboard 및 GPIO 동작 테스트 지원

---