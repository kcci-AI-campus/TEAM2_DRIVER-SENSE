## 🚗 TEAM_2_DRIVER-SENSE

Raspberry Pi와 카메라를 활용하여 운전자의 상태를 실시간으로 감지하고, 졸음 및 주의 분산 상황 발생 시 LED와 부저를 통해 경고하는 **운전자 모니터링 시스템**입니다.

### 👥 Team Introduction | 팀 소개

**TEAM 2 DRIVER-SENSE**

| 역할                  | 이름   |     |
| ------------------- | ---- | --- |
| 👑 **Team Leader    | 팀장** | 김동민 |
| 👨‍💻 **Team Member | 팀원** | 곽지균 |
| 👨‍💻 **Team Member | 팀원** | 김동욱 |
| 👨‍💻 **Team Member | 팀원** | 김동은 |

TEAM 2는 영상 처리와 Raspberry Pi GPIO 제어를 결합하여 운전자의 상태를 실시간으로 감지하고, 졸음 및 주의 분산 상황을 경고하는 **Driver Monitoring System(DMS)**을 구현하는 것을 목표로 프로젝트를 진행하였습니다.

### ✨ Main Features | 주요 기능

* 👁️ **Eye Closing Detection | 눈 감김 감지**
* 🥱 **Yawn Detection | 하품 감지**
* 🧑 **Face Detection | 얼굴 감지**
* 👀 **Gaze & Head Direction Detection | 시선 및 고개 방향 감지**
* ⚠️ **Driver Absence / Distraction Warning | 운전자 미감지 및 주의 분산 경고**
* 🚨 **LED & Active Buzzer Warning | LED 및 액티브 부저 경고**
* 🔘 **Push Button Alert Reset | 누름버튼 경고 해제**
* 📷 **Real-time Camera Monitoring | 실시간 카메라 모니터링**

### 💻 사용 프로그램 및 개발 환경

* **Python** : 운전자 상태 감지 및 전체 시스템 동작 구현
* **OpenCV** : 카메라 영상 입력 및 실시간 영상 처리
* **NumPy** : 영상 데이터 및 수치 연산
* **Haar Cascade** : 카메라 영상에서 얼굴 검출
* **Raspberry Pi GPIO** : LED, 부저, 누름버튼 제어
* **Git / GitHub** : 코드 관리 및 팀 프로젝트 공유
* **Raspberry Pi OS** : Raspberry Pi 개발 환경

### 🔩 준비물

* Raspberry Pi
* Webcam / Camera
* 브레드보드
* 액티브 부저 모듈
* 빨간색 LED
* 노란색 LED
* 초록색 LED
* 220~330Ω 저항
* 누름버튼
* 암-수 점퍼선
* 수-수 점퍼선
* 트랜지스터
* 건전지 및 건전지 소켓

### 🚦 시스템 동작

운전자의 상태를 카메라를 통해 실시간으로 분석하고 상태에 따라 LED와 부저를 동작시킵니다.

* 🟢 **NORMAL | 정상** : 초록색 LED 점등
* 🟡 **CAUTION | 주의** : 노란색 LED 점등
* 🔴 **DANGER | 위험** : 빨간색 LED 점등 및 부저 작동

위험 상태에서 운전자가 누름버튼을 누르면 경고를 해제하고 다시 정상 상태로 복귀합니다.

### 🔄 동작 과정

```text
카메라 영상 입력
        ↓
운전자 얼굴 감지
        ↓
눈 감김 / 하품 / 시선 / 고개 방향 분석
        ↓
운전자 상태 판단
        ↓
정상 → 초록 LED
주의 → 노란 LED
위험 → 빨간 LED + 부저
        ↓
누름버튼 입력
        ↓
경고 해제 및 정상 상태 복귀
```

### 🎯 프로젝트 목표

카메라 기반 영상 처리와 Raspberry Pi GPIO 제어를 결합하여 운전자의 졸음 및 주의 분산 상태를 감지하고, 위험 상황 발생 시 운전자에게 즉각적인 경고를 제공하는 **Driver Monitoring System(DMS)**의 기본 구조를 구현하는 것을 목표로 합니다.
