# 🚗 TEAM_2_DRIVER-SENSE

Raspberry Pi와 웹캠을 활용하여 운전자의 상태를 실시간으로 분석하고, 졸음 및 주의이탈 상황을 감지하여 운전자에게 경고하는 **운전자 상태 감지 시스템**입니다.

카메라 영상을 기반으로 눈 감김, 하품, 시선 방향, 고개 방향, 얼굴 미검출 등의 행동을 분석하며, 상태에 따라 LED를 통해 운전자의 상태를 표시합니다. 또한 외부 누름버튼을 이용하여 경고 상태를 해제하고 NORMAL 상태로 복귀할 수 있도록 구현하고 있습니다.

---

## 👥 Team Introduction | 팀 소개

### TEAM 2 - DRIVER-SENSE

| 역할                         | 이름      | 담당 역할                                                         |
| -------------------------- | ------- | ------------------------------------------------------------- |
| 👑 **Team Leader | 팀장**    | **김동민** | 프로젝트 주제 선정 및 전체 기획, 기능·알고리즘 구성, 준비물 선정, 하드웨어 회로 및 GPIO 구성 설계  |
| 👨‍💻 **Team Member | 팀원** | **곽지균** | 운전자 상태 판단 알고리즘, Calibration 및 State 전이 로직 개발, GPIO 및 외부 버튼 연동 |
| 👨‍💻 **Team Member | 팀원** | **김동욱** | 웹캠 기반 운전자 행동 감지 코드 개발, 시선·눈·고개·AFK 감지 기능 및 GPIO 연동            |
| 🔧 **Team Member | 팀원**    | **김동은** | 위험 상황 및 기능 아이디어 도출, 프로그램 기능 분석, 회로 및 시스템 테스트 지원               |

---

## ✨ Main Features | 주요 기능

* 👁️ **Eye Closing Detection | 눈 감김 감지**
* 🥱 **Yawn Detection | 하품 감지**
* 👀 **Gaze Detection | 시선 방향 감지**
* 🧑 **Face Detection | 얼굴 감지**
* 🙇 **Head Direction Detection | 고개 방향 감지**
* ⚠️ **Driver Absence Detection | 운전자 미감지**
* 🚨 **Driver Distraction Warning | 주의이탈 경고**
* 💡 **LED Status Indicator | LED 상태 표시**
* 🔘 **Push Button Alert Reset | 누름버튼 경고 해제**
* 📷 **Real-time Camera Monitoring | 실시간 카메라 모니터링**
* 🎯 **Calibration | 사용자 기준값 보정**

---

# 💻 사용 프로그램 및 개발 환경

| 구분      | 사용 기술               | 용도                   |
| ------- | ------------------- | -------------------- |
| 운영체제    | **Raspberry Pi OS** | Raspberry Pi 개발 환경   |
| 개발 언어   | **Python**          | 전체 프로그램 및 알고리즘 구현    |
| 영상 처리   | **OpenCV**          | 웹캠 영상 입력 및 실시간 영상 처리 |
| 데이터 처리  | **NumPy**           | 영상 데이터 및 수치 연산       |
| 얼굴 검출   | **Haar Cascade**    | 운전자 얼굴 검출            |
| 하드웨어 제어 | **GPIO**            | LED 및 누름버튼 제어        |
| 카메라 입력  | **MJPG**            | 웹캠 프레임 처리 속도 개선      |
| 형상 관리   | **Git / GitHub**    | 프로젝트 코드 관리 및 공유      |

---

# 🔩 준비물

* Raspberry Pi
* Webcam
* Breadboard
* 초록색 LED
* 노란색 LED
* 빨간색 LED
* 220~330Ω 저항
* Push Button
* 암-수 점퍼선
* 수-수 점퍼선
* Active Buzzer
* Transistor
* 외부 전원용 건전지 및 건전지 소켓

> Active Buzzer는 초기 경고 장치로 활용할 예정이었으나, Raspberry Pi GPIO의 3.3V 출력만으로 안정적인 구동이 어려워 트랜지스터와 별도 전원 사용 여부를 검토하였습니다. 현재는 실제 구현 안정성을 고려하여 적용 여부를 계속 검토하고 있습니다.

---

# 🚦 운전자 상태

프로그램은 카메라 영상을 분석하여 운전자의 상태를 여러 단계로 구분합니다.

* 🟢 **NORMAL | 정상**
* 🟡 **CAUTION | 주의**
* ⚠️ **WARNING | 경고**
* 😴 **DROWSY | 졸음**
* 👀 **DISTRACTED | 주의이탈**
* 🚫 **NO DRIVER | 운전자 미감지**

각 상태는 눈 감김 시간, 하품 횟수, 시선 방향, 고개 방향, 얼굴 검출 여부 등의 조건을 조합하여 판단합니다.

---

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

---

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

# 👥 Team Role Summary | 최종 역할 정리

### 👑 김동민 — Project Planning & Hardware Design

**프로젝트 기획 · 시스템 설계 · 하드웨어 구성**

프로젝트 팀장으로서 프로젝트의 주제와 전체 개발 방향을 설정하고, 운전자 상태 감지에 필요한 기능 및 전체 알고리즘을 기획하였습니다.

또한 Raspberry Pi, Breadboard, LED, Push Button, Active Buzzer 등 필요한 부품을 선정하고 GPIO 핀 배치 및 실제 회로 연결 방식을 설계하였습니다.

2일차에는 LED 극성, 저항, 버튼 및 GND 연결 구조를 실제 회로 수준으로 구체화하고, Buzzer의 전압 문제를 확인하여 Transistor와 외부 전원을 이용한 구동 방법을 검토하였습니다.

### 👨‍💻 곽지균 — Driver Algorithm & GPIO Integration

**운전자 상태 판단 알고리즘 · 상태 전이 · 하드웨어 연동**

운전자의 하품, 눈 감김, 시선 및 고개 방향 등 여러 행동을 조합하여 운전자 상태를 판단하는 알고리즘 개발을 담당하였습니다.

Calibration, Threshold, State 전이, Count Reset 등의 프로그램 로직을 구현하였으며 GPIO LED와 외부 Push Button을 프로그램과 연동하는 작업을 진행하였습니다.

### 👨‍💻 김동욱 — Computer Vision & Driver Detection

**영상 처리 · 운전자 행동 감지 · Python 코드 개발**

웹캠을 이용해 운전자의 눈, 시선, 고개 방향 및 얼굴 검출 상태를 분석하는 기능을 개발하였습니다.

눈 깜빡임, 장시간 눈 감김, AFK, Calibration 기능 등을 구현하였으며 이후 Raspberry Pi GPIO를 이용한 LED 및 Push Button 연동 작업에도 참여하였습니다.

### 🔧 김동은 — Function Analysis & System Test

**아이디어 도출 · 기능 분석 · 시스템 테스트**

운전 중 발생 가능한 위험 상황을 구상하여 프로젝트 기능 아이디어 도출에 참여하였으며, 구현된 프로그램의 전체 기능과 State 전환 조건을 분석하고 정리하였습니다.

또한 Breadboard 회로 구성과 프로그램 테스트 과정에 참여하여 시스템의 전체적인 동작 검증을 지원하였습니다.

---

# 🔌 GPIO 구성

현재 테스트에 사용한 GPIO 구성입니다.

| GPIO       | 역할             |
| ---------- | -------------- |
| **GPIO17** | 상태 표시 LED      |
| **GPIO27** | 상태 표시 LED      |
| **GPIO22** | 상태 표시 LED      |
| **GPIO23** | Push Button 입력 |

LED는 운전자 상태를 시각적으로 표시하고, Push Button은 위험 상태에서 운전자가 경고를 확인했다는 입력으로 사용합니다.

---

# ⚠️ 현재 개선 사항

현재 다음 항목을 중심으로 추가 개선을 진행하고 있습니다.

* 하품 반복 감지 정확도 개선
* 눈 깜빡임 Threshold 조정
* 눈 감김 판단 정확도 향상
* 시선 방향 감지 정확도 향상
* 고개 방향 감지 정확도 향상
* Calibration 안정화
* NORMAL 상태 Green LED 동작 확인
* GPIO 전체 동작 최종 테스트
* Push Button 입력 후 초기화할 Count 범위 결정
* UI 구성 개선
* Active Buzzer 실제 적용 여부 검토

---

# 🎯 Project Objective | 프로젝트 목표

본 프로젝트는 웹캠을 이용한 **Computer Vision 기반 운전자 행동 분석**과 Raspberry Pi의 **GPIO Hardware Control**을 결합하여 실제 차량에 적용되는 Driver Monitoring System의 기본 구조를 구현하는 것을 목표로 합니다.

단순히 눈을 감았는지만 확인하는 것이 아니라 눈, 하품, 시선, 고개 방향, 운전자 미감지 등의 여러 행동을 종합적으로 판단하여 운전자의 상태를 구분하고, 위험 상황 발생 시 시각적 경고를 제공하도록 시스템을 구현하고 있습니다.

> **Detect the Driver. Analyze the Condition. Prevent the Danger.**
> 운전자를 감지하고, 상태를 분석하고, 위험을 예방한다.
