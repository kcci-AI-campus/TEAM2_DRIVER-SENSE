# 🚗 TEAM2 DRIVER SENSE : 웹캠 기반 실시간 운전자 졸음 및 주의이탈 감지·경고 시스템

# ![DRIVER-SENSE 실행 화면](./image/face.png)

Raspberry Pi와 웹캠을 활용하여 운전자의 상태를 실시간으로 분석하고, 졸음 및 주의이탈 상황을 감지하여 운전자에게 경고하는 **운전자 상태 감지 시스템**입니다.

카메라 영상을 기반으로 눈 감김, 하품, 시선 방향, 고개 방향, 얼굴 미검출 등의 행동을 분석하며, 상태에 따라 LED를 통해 운전자의 상태를 표시합니다. 또한 외부 누름버튼을 이용하여 경고 상태를 해제하고 NORMAL 상태로 복귀할 수 있도록 구현하고 있습니다.

---
# 📑 프로젝트 목차

| 구분 | 내용 |
|:---:|---|
| 01 | [👥 팀 소개](./section/Team%20Introduction.md) |
| 02 | [✨ 주요 기능](./section/Key%20Features.md) |
| 03 | [💻 개발 환경](./section/Development%20Environment.md) |
| 04 | [🔩 준비물](./section/Materials.md) |
| 05 | [🚦 운전자 상태](./section/Driver%20Status.md) |
| 06 | [🔄 시스템 동작 과정](./section/System%20Workflow.md) |
| 07 | [📅 개발 이력](./daily/driver_drowsiness_project_development_history_v2.md) |
| 08 | [👥 팀원별 최종 역할](./section/Team%20Roles.md) |
| 09 | [🔌 GPIO 구성](./section/GPIO%20Configuration.md) |
| 10 | [⚠️ 현재 개선 사항](./section/Current%20Limitations.md) |
| 11 | [🎯 프로젝트 목표](./section/Project%20Goals.md) |

## 👥 Team Introduction | 팀 소개

**TEAM 2 - DRIVER-SENSE**

| 구분 | 이름 | 주요 역할 |
|---|---|---|
| 👑 팀장 | 김동민 | 프로젝트 기획 / 시스템 설계 / 하드웨어 구성 / 기능 통합 |
| 👨‍💻 팀원 | 곽지균 | 운전자 상태 알고리즘 / State 제어 / GPIO 연동 / 기능 최적화 |
| 👨‍💻 팀원 | 김동욱 | 영상 처리 / 운전자 행동 감지 / Calibration / GPIO 연동 |
| 🔧 팀원 | 김동은 | 기능 아이디어 / 동작 로직 분석 / 회로 구성 / 시스템 테스트 |

> DRIVER-SENSE는 특정 인원에게 개발 영역을 완전히 분리하기보다  
> **기획 → 알고리즘 설계 → 영상 처리 → GPIO 회로 구성 → 기능 테스트 → 시스템 통합** 과정에  
> 팀원 전원이 함께 참여하며 개발하였습니다.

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

# 📅 Development Log | 개발 이력

## 👥 Team Role Summary | 팀 역할 정리

### 👑 김동민 — Project Planning & System Integration

**프로젝트 기획 · 시스템 설계 · 하드웨어 구성 · 기능 통합**

프로젝트 팀장으로서 제한된 개발 기간과 사용 가능한 장비를 고려하여 DRIVER-SENSE의 전체 프로젝트 방향과 핵심 기능을 기획하였습니다.

운전자의 눈 감김, 하품, 시선 이탈, 고개 움직임, 운전자 미감지 등 실제 주행 중 발생할 수 있는 다양한 위험 상황을 분석하고, 이를 하나의 운전자 상태 판단 시스템으로 구성하기 위한 전체 동작 시나리오와 기능 흐름을 설계하였습니다.

Raspberry Pi, Breadboard, LED, Push Button, Active Buzzer 등 프로젝트에 필요한 하드웨어 부품을 선정하고 GPIO 핀 배치, LED 극성, 저항, 버튼 및 GND 연결 구조 등 실제 회로 구성 방식을 구체화하였습니다.

특히 Buzzer의 구동 전압 문제를 확인하고 Transistor 및 외부 전원을 활용하는 구동 방식을 검토하는 등 하드웨어 구현 과정에서 발생할 수 있는 문제점을 분석하였습니다.

또한 팀원들과 운전자 상태 판단 기준, 경고 단계, Push Button을 이용한 경고 해제 방식, UI 구성 및 추가 기능을 지속적으로 논의하며 영상 처리 프로그램과 GPIO 하드웨어가 하나의 시스템으로 동작할 수 있도록 전체 통합 방향을 조정하였습니다.


### 👨‍💻 곽지균 — Driver State Algorithm & System Control

**운전자 상태 판단 알고리즘 · State 제어 · GPIO 연동 · 기능 최적화**

운전자의 눈 감김, 하품, 시선 방향, 고개 움직임 등 여러 행동 데이터를 종합하여 운전자 상태를 판단하는 핵심 알고리즘 개발에 참여하였습니다.

Calibration을 통해 운전자별 기준값을 설정하고 Threshold 값을 조정하여 정상 상태, 주의 상태, 위험 상태를 구분할 수 있도록 프로그램의 상태 판단 로직을 구성하였습니다.

하품 횟수 Count, 운전자 미감지 경고, 고개 및 눈동자 방향 판단, 복합 행동 기반 경고 조건 등 다양한 상태 변화 로직을 구현하고 State 전환 과정의 안정성을 높이기 위한 테스트를 진행하였습니다.

또한 영상 처리 결과를 Raspberry Pi GPIO와 연동하여 LED, Push Button 등의 외부 장치가 운전자 상태에 따라 동작할 수 있도록 프로그램과 하드웨어 간의 연결 구조를 구현하고 검증하였습니다.

팀원들과 지속적으로 Threshold 및 State 조건을 비교·조정하며 실제 환경에서 발생하는 오감지와 미감지를 줄이기 위한 기능 최적화 작업에도 참여하였습니다.


### 👨‍💻 김동욱 — Computer Vision & Driver Detection

**영상 처리 · 운전자 행동 감지 · Calibration · Python 기능 구현**

웹캠을 통해 입력되는 실시간 영상에서 운전자의 얼굴과 행동을 분석하는 Computer Vision 기능 개발을 담당하였습니다.

운전자의 눈 깜빡임 및 장시간 눈 감김, 고개 방향, 시선 이동, 얼굴 감지 상태 등을 분석하여 운전자의 졸음 및 집중력 저하 상황을 판단할 수 있도록 영상 처리 기능을 구현하였습니다.

운전자마다 얼굴 위치와 눈동자 기준값이 다를 수 있다는 점을 고려하여 Calibration 기능 개발에 참여하고, 초기 기준값을 기반으로 행동을 비교할 수 있도록 프로그램 구조를 구성하였습니다.

또한 AFK 및 운전자 미감지 상태, 일정 시간 이상 눈 감김, 고개 움직임 등 실제 주행 상황에서 발생할 수 있는 다양한 행동을 테스트하며 감지 성능을 개선하였습니다.

이후 Raspberry Pi GPIO를 이용한 LED 및 Push Button 제어에도 참여하여 영상 인식 결과가 실제 하드웨어 동작으로 이어질 수 있도록 시스템 통합 및 테스트를 진행하였습니다.


### 🔧 김동은 — Function Design & System Validation

**기능 아이디어 · 동작 로직 분석 · 하드웨어 구성 · 시스템 검증**

프로젝트 초기 단계에서 실제 운전 중 발생할 수 있는 다양한 위험 상황과 사용자 행동을 분석하고 DRIVER-SENSE에 적용할 수 있는 기능 아이디어를 제안하였습니다.

눈 감김이나 하품과 같은 단일 행동뿐만 아니라 고개 움직임, 시선 이탈, 운전자 미감지 등 다양한 상황을 시스템이 어떻게 판단해야 하는지 팀원들과 함께 논의하며 전체 기능 구체화 과정에 참여하였습니다.

구현된 프로그램의 State 전환 조건과 경고 동작 과정을 분석하여 정상 상태에서 주의 및 위험 상태로 변경되는 과정이 자연스럽게 동작하는지 확인하고, 기능별 테스트 및 오류 상황 검토를 진행하였습니다.

또한 Breadboard를 이용한 LED, Push Button, Buzzer 등의 회로 구성 과정에 참여하여 실제 연결 상태를 확인하고, 영상 처리 프로그램과 GPIO 외부 장치가 함께 동작하는 과정에서 발생하는 문제를 테스트하였습니다.

프로젝트 개발 후반에는 전체 시스템을 직접 실행하며 운전자 감지, 경고 발생, 하드웨어 출력, 상태 복귀 과정이 의도한 시나리오대로 동작하는지 검증하고 개선 사항을 팀원들과 공유하였습니다.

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
