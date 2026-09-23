# 웹캠 기반 졸음/집중도 감지기 개발 이력 v2

> 기준: 사용자가 제공한 `project file.zip` 내부 Python 파일의 실제 코드 구조, 파일명, 기능 추가/변경 사항을 비교하여 개발 순서를 재구성함.  
> ZIP 내부의 일부 초기 파일은 수정 시각이 동일하게 기록되어 있어 파일 timestamp만으로 정확한 생성 순서를 판단하기 어렵다. 따라서 **파일명 + 코드 기능 증가 순서 + 이전/후속 코드의 구조적 유사성**을 기준으로 순서를 정리했다.

---

## 1. 전체 개발 계보

```text
test_face.py
    ↓
face_webcam.py
    ↓
eye_test.py
    ↓
drowsiness_full.py
    ↓
drowsiness_full_2.py
    ↓
drowsiness_full_3.py
    ↓
drowsiness_full_4.py
    ↓
drowsiness_full_5.py
    ↓
Iris.py
    ↓
Iris_2.py
    ↓
Iris_3.py
    ↓
combi.py
    ↓
combi_2.py
    ↓
combi_3_compact.py
    ↓
combi_4_frame.py
    ↓
combi_5_fps.py
    ↓
combi_6_yawn_drowsy_buzz.py
    ↓
combi_7_calibration_delay.py
    ↓
combi_8_reset_calibration.py
    ↓
combi_9_space_start_calibration.py
    ↓
combi_10_button_normal_reset.py
    ↓
combi_final_maybe.py
    ↓
combi_final_maybe_2.py
    ↓
combi_final_maybe_3.py
```

`sample.py`는 TFLite + HandDetector를 이용한 가위바위보/손 인식 예제 코드로 확인되며, 본 졸음 감지 프로젝트의 직접적인 개발 계보에서는 제외했다.

---

## 2. 개발 이력 상세

| 날짜 | 파일명 | 발생한 문제점 / 개발 필요사항 | 개선 방향 | 개선 방향의 코드 원리 | 후속 모델 및 파일명 |
|---|---|---|---|---|---|
| 9/21 초기 | `test_face.py` | Raspberry Pi 환경에서 MediaPipe Face Landmarker 모델 자체가 정상적으로 로딩되는지 확인 필요 | 얼굴 검출 전에 모델 로딩만 단독 검증 | `FaceLandmarkerOptions`에 `models/face_landmarker.task`를 지정하고 `RunningMode.IMAGE`로 객체 생성 성공 여부만 확인. 영상처리 문제와 모델 설치 문제를 분리 | `face_webcam.py` |
| 9/21 초기 | `face_webcam.py` | 정적 모델 로딩은 가능하지만 실제 USB 웹캠 영상에서 얼굴 landmark 검출 가능 여부 확인 필요 | MediaPipe와 OpenCV Webcam 통합 | `cv2.VideoCapture(0)`으로 프레임 입력 → 좌우 반전 → BGR→RGB 변환 → `mp.Image` 생성 → `detect_for_video()` 수행. 검출된 얼굴의 전체 landmark를 화면에 표시 | `eye_test.py` |
| 9/21 초기 | `eye_test.py` | 얼굴 검출만으로는 졸음을 판단할 수 없음 | EAR 기반 눈 감김 검출 추가 | 양쪽 눈의 6개 landmark를 이용해 EAR 계산. `EAR_THRESHOLD=0.20` 미만 상태의 시작 시간을 저장하고 1.5초 이상 지속되면 `DROWSINESS!` 출력 | `drowsiness_full.py` |
| 9/21 | `drowsiness_full.py` | 눈 감김만으로는 하품과 고개 움직임 같은 다른 졸음 징후를 반영할 수 없음 | MAR 하품 검출 + Head Pose 추가 | 입 상/하 landmark 거리와 좌/우 너비 비율로 MAR 계산. 6개 얼굴 landmark와 `solvePnP()`를 이용해 3D Head Pose의 Pitch/Yaw/Roll 계산 | `drowsiness_full_2.py` |
| 9/21 | `drowsiness_full_2.py` | `solvePnP` 기반 Head Pose가 복잡하고 실제 얼굴 움직임에 따라 안정성이 떨어질 수 있음 | Head Pose를 얼굴 상대좌표 기반 방식으로 단순화 | 코의 위치를 얼굴 좌우폭과 이마-턱 높이로 정규화한 `head_x`, `head_y`로 계산. 임계값을 이용해 LEFT/RIGHT/UP/DOWN/CENTER 판정 | `drowsiness_full_3.py` |
| 9/21 | `drowsiness_full_3.py` | 고개가 순간적으로 정면을 벗어나는 것과 실제 주의이탈을 구분할 필요 | 지속시간 기반 DISTRACTED 상태 추가 | `head_status != CENTER` 상태가 시작된 시간을 저장하고 3초 이상 지속될 때 주의이탈로 판단. 동시에 Head Y 임계값을 실제 측정값에 맞게 `-0.05 / 0.16`으로 보정 | `drowsiness_full_4.py` |
| 9/21 | `drowsiness_full_4.py` | 눈감김 시간만으로는 Blink 빈도, 장시간 눈감김 비율, 운전자 이탈 등을 반영할 수 없음 | Blink / PERCLOS / Face Missing / Buzzer 구조 추가 | `was_eye_closed`를 이용해 눈을 다시 뜨는 순간 Blink를 카운트. 최근 60초의 눈 감김 상태를 `deque`에 저장해 PERCLOS 계산. 얼굴 미검출 시간을 누적해 Driver Away 판정. Buzzer 함수는 향후 GPIO 연결을 위한 placeholder로 구성. DROWSY 기준도 1.5초→2초로 변경 | `drowsiness_full_5.py` |
| 9/21 | `drowsiness_full_5.py` | `drowsiness_full_4`의 PERCLOS가 프레임 개수 기준이어서 FPS 변화에 따라 실제 시간 비율과 차이가 발생할 수 있음 | PERCLOS를 프레임 기반에서 시간 기반으로 수정 | 이전 프레임 시각과 현재 시각의 `delta_time`을 계산하고 `(timestamp, total_dt, closed_dt)`를 저장. `sum(closed_dt) / sum(total_dt)`로 실제 시간 기준 PERCLOS 계산 | `Iris.py` |
| 9/21 | `Iris.py` | 고개 방향만으로는 운전자가 머리는 정면이지만 눈만 다른 곳을 보는 상황을 검출할 수 없음 | Iris landmark를 이용한 시선 방향 검출 추가 | MediaPipe 468~477 iris landmark의 중심을 계산하고 눈의 좌/우/상/하 경계 안에서 홍채의 상대 위치를 0~1 비율로 정규화. LEFT/RIGHT/UP/DOWN/CENTER 시선 상태 추가 | `Iris_2.py` |
| 9/21 | `Iris_2.py` | 기존 수직 시선 비율이 눈꺼풀 높이 변화의 영향을 많이 받아 UP/DOWN 오판 발생 | 수직 Gaze 계산 방식을 변경 | 눈 위/아래 landmark를 제거하고, 양쪽 눈꼬리의 평균 Y를 기준점으로 사용. `(iris_y - eye_center_y) / eye_width`로 수직 변위를 계산해 얼굴 크기에 대해 정규화. UP/DOWN 임계값을 `-0.035 / 0.055`로 재설정 | `Iris_3.py` |
| 9/21 | `Iris_3.py` | 사람마다 정면을 볼 때 gaze_y 기준값이 0이 아니며 고정 상/하 임계값으로 오판 가능 | 정면 실측값 + Margin 방식 적용 | 정면 실측 `GAZE_Y_CENTER=-0.087`을 기준으로 `GAZE_Y_MARGIN=0.04`를 적용. `center±margin` 범위는 CENTER, 범위를 벗어나면 UP/DOWN으로 판정 | `combi.py` |
| 9/21 | `combi.py` | EAR, MAR, Head, Gaze, PERCLOS 등 개별 기능이 여러 파일로 분리되어 있고 단일 위험상태 판단 구조가 없음 | DriverSense 통합 Prototype 작성 | 5초 Calibration으로 개인 EAR/Head/Gaze 기준값 산출. Blink, Long Blink, PERCLOS, Yawn, Yawn Watch, Head Down, Down+Closed, Nod, Face Missing, Blink Frequency를 통합하고 `NORMAL / CAUTION / WARNING / DROWSY / DISTRACTED / SEARCHING / NO DRIVER` 상태로 판단. DROWSY latch와 recovery 조건도 도입 | `combi_2.py` |
| 9/21 | `combi_2.py` | `combi.py`는 LED/Buzzer 함수가 placeholder 수준이라 실제 Raspberry Pi GPIO 하드웨어와 연결되지 않음 | GPIO Hardware Mode + Virtual Hardware + ACK 추가 | `HARDWARE_ENABLED`에 따라 `gpiozero`의 `LED`, `Buzzer`, `Button`을 실제 생성. BCM17/27/22 LED, BCM18 Buzzer, BCM23 Button 지정. `BuzzerController`에서 시간 기반 패턴을 비동기로 재생하고 외부 버튼/`r` 키 ACK 시 일정시간 음소거 | `combi_3_compact.py` |
| 9/21 | `combi_3_compact.py` | `combi_2.py`가 주석과 줄바꿈이 많아 코드가 지나치게 길고 수정·확인이 불편 | 코드 Compact화 | 실제 AST 비교 기준 `combi_2.py`와 기능적으로 동일. 긴 주석과 불필요한 개행을 줄여 유지보수가 쉬운 형태로 정리한 버전이며 알고리즘 변경은 없음 | `combi_4_frame.py` |
| 9/21 | `combi_4_frame.py` | 실제 처리 속도를 화면에서 즉시 확인하기 어려움 | Frame Counter와 FPS 표시 추가 | `frame_count`, `fps_frame_count`, `fps_start`를 이용해 전체 프레임 번호와 1초 단위 평균 FPS를 계산하여 화면에 표시 | `combi_5_fps.py` |
| 9/21 | `combi_5_fps.py` | Raspberry Pi에서 카메라 입력이 느려 전체 FPS가 약 6~7 수준으로 떨어지고, 병목이 Camera Read인지 MediaPipe 추론인지 확인하기 어려움 | MJPG 설정 + 추론 해상도 축소 + 성능 측정 추가 | 웹캠 FOURCC를 MJPG, 640×480, 30 FPS, Buffer 1로 설정. MediaPipe 추론은 320×240 resize 영상으로 수행. `time.perf_counter()`로 READ ms와 INFER ms를 각각 측정하여 화면 출력. 실제 운용에서 약 15 FPS 수준으로 개선 | `combi_6_yawn_drowsy_buzz.py` |
| 9/21 | `combi_6_yawn_drowsy_buzz.py` | 동일한 하품이 여러 번 카운트될 수 있고 DROWSY 부저가 패턴 재생 후 종료되어 강한 경고 유지가 어려움 | Yawn Reset 조건 + DROWSY Continuous Buzzer 추가 | 하품 발생 후 `MAR < 0.20`이 0.25초 지속되어야 다시 새로운 하품을 받을 수 있도록 hysteresis 적용. YAWN_TIME은 0.8초로 조정. DROWSY에서는 `continuous_on()`으로 부저를 계속 켜고 ACK 입력 전까지 유지. ACK는 DROWSY 상태를 유지한 채 부저만 정지 | `combi_7_calibration_delay.py` |
| 9/22 | `combi_7_calibration_delay.py` | 프로그램 실행 직후 Calibration이 시작되어 사용자가 정면 자세를 준비하기 어려움 | Calibration 전 준비시간 5초 추가 | `CALIBRATION_DELAY=5.0`을 두고 Calibration 전에 별도 loop에서 `GET READY`, `START IN`을 표시한 뒤 5초가 지나면 실제 Calibration을 시작 | `combi_8_reset_calibration.py` |
| 9/22 | `combi_8_reset_calibration.py` | Calibration을 다시 수행하려면 프로그램을 종료하고 재실행해야 함 | Runtime 중 `c` Reset/Recalibration 기능 추가 | Calibration과 Runtime을 외부 `while True` 구조 안에 넣고 `reset_requested` 플래그 사용. `c` 입력 시 Runtime을 빠져나와 변수들을 다시 초기화하고 Calibration 단계부터 재실행 | `combi_9_space_start_calibration.py` |
| 9/22 | `combi_9_space_start_calibration.py` | 5초 자동 Countdown보다 사용자가 준비를 마친 뒤 직접 Calibration을 시작하는 방식이 더 편리함 | 최초 Calibration 시작을 Space 입력 방식으로 변경 | `first_start=True`일 때 `PRESS SPACE TO START` 화면을 무기한 표시하고 Space 입력 후 Calibration 시작. 이후 `c` Reset에서는 Space 대기 없이 즉시 Calibration 수행 | `combi_10_button_normal_reset.py` |
| 9/22 | `combi_10_button_normal_reset.py` | DROWSY에서 ACK 버튼을 눌러도 부저만 꺼지고 State/Red LED가 계속 DROWSY로 유지 | ACK 입력 시 NORMAL 복귀 기능 추가 | GPIO callback에서 직접 전체 상태를 변경하지 않고 `ack_reset_requested=True`만 설정. 메인 Runtime loop에서 DROWSY latch, 눈감김 timer, 일부 PERCLOS/Yawn/Nod 데이터를 초기화하고 `current_final_state='NORMAL'`, `set_led('NORMAL')` 수행 | `combi_final_maybe.py` |
| 9/22 | `combi_final_maybe.py` | `combi_10_button_normal_reset`은 ACK Reset 후 일부 누적 상태가 남아 다음 프레임에서 다시 WARNING/DROWSY로 올라갈 가능성이 있음 | DROWSY ACK Reset 범위를 확대 | ACK 요청 시 Blink, Long Close, Yawn, Nod, PERCLOS, `valid_runtime`, 하품 활성 상태, Nod 중간 상태 등을 함께 초기화. Calibration 기준값은 유지하여 재Calibration 없이 새로운 감시 구간으로 시작 | `combi_final_maybe_2.py` |
| 9/23 | `combi_final_maybe_2.py` | DROWSY가 반복되어도 버튼을 누르면 매번 동일하게 NORMAL로 복귀하여 반복 졸음의 위험도가 반영되지 않음 | 최근 60초 DROWSY Event Count 기반 단계적 ACK 도입 | `drowsy_event_times=deque()`에 **새 DROWSY 진입 순간만 1회 기록**. `drowsy_event_armed`로 프레임 단위 중복 카운트를 방지하고 안전 상태 1초 후 다음 이벤트를 받을 수 있게 re-arm. 1회 ACK→NORMAL, 2회 ACK→WARNING 3초, 3회 이상→`REPEATED DROWSINESS` DROWSY/Red 유지 + 부저만 OFF | `combi_final_maybe_3.py` |
| 9/23 | `combi_final_maybe_3.py` | REPEATED DROWSINESS에 도달한 뒤 Reset 외에는 빠져나올 수 없고, 반복 졸음 이후 강제 휴식 및 기록 관리가 없음 | 자연 회복 + 추가 졸음 시 강제 휴식 + 휴식 부족 경고 + Event Log 저장 | Repeated 상태에서 회복 timer를 운용하고 단계적으로 DROWSY→WARNING→NORMAL 전이. 회복 도중 새로운 DROWSY 발생 시 `rest_required_latched=True`로 전환하고 `TAKE A REST / STOP THE DRIVING` 표시. `s`로 STOP Mode 진입 시 휴식 timer 시작, 휴식 완료 전 `d` 입력 시 WARNING + `NOT ENOUGH REST`, 완료 후 `d` 입력 시 모든 위험 Count 초기화 후 NORMAL DRIVE 시작. 새로운 DROWSY Event 시 `YYYY-MM-DD HH:MM:SS`를 `drowsy_events.csv`에 append하고 화면에는 `deque(maxlen=3)`로 최근 3개만 표시. 현재 ZIP 버전의 시연용 설정은 Recovery 30초, DROWSY→WARNING 15초, Mandatory Rest 30초이며 Recovery 조건은 `head_status == 'CENTER' and raw_state != 'DROWSY'`로 완화되어 있음 | 현재 최신 버전 |

---

## 3. 단계별 개발 구조

### 단계 1 — MediaPipe / Webcam 기반 확보

```text
test_face.py
→ face_webcam.py
→ eye_test.py
```

핵심 목적은 **모델 로딩 → 실시간 얼굴 Landmark → EAR 기반 눈 감김** 순으로 최소 기능을 하나씩 검증하는 것이었다.

---

### 단계 2 — 단일 졸음 지표에서 복합 행동 검출로 확장

```text
drowsiness_full.py
→ drowsiness_full_2.py
→ drowsiness_full_3.py
→ drowsiness_full_4.py
→ drowsiness_full_5.py
```

이 단계에서 다음 기능이 순차적으로 추가되었다.

- EAR 기반 눈 감김
- MAR 기반 하품
- Head Direction
- 지속시간 기반 Distracted
- Blink Count
- Face Missing / Driver Away
- PERCLOS
- 시간 기반 PERCLOS 보정

특히 `drowsiness_full_4.py → drowsiness_full_5.py`는 단순 기능 추가보다 **PERCLOS 계산 정확도 개선**에 해당한다.

---

### 단계 3 — Iris 기반 시선 추적 개선

```text
Iris.py
→ Iris_2.py
→ Iris_3.py
```

초기에는 눈의 사각 영역 안에서 홍채 위치를 비율로 계산했지만, 수직 시선의 오판이 발생하면서 다음과 같이 변화했다.

```text
눈 위/아래 경계 기준 비율
→ 눈꼬리 중앙 대비 signed Y offset
→ 실측 CENTER 값 + Margin 방식
```

이 과정에서 최종적으로 시선의 UP/DOWN 판정을 단순 고정 threshold가 아닌 **정면 기준값 주변 허용범위 방식**으로 변경했다.

---

### 단계 4 — 통합 상태 판단 시스템

```text
combi.py
→ combi_2.py
→ combi_3_compact.py
```

`combi.py`에서 이전의 개별 검출 기능을 하나의 DriverSense 상태 판단 구조로 통합했다.

주요 State:

- `NORMAL`
- `CAUTION`
- `WARNING`
- `DROWSY`
- `DISTRACTED`
- `SEARCHING`
- `NO DRIVER`

또한 다음 복합 조건을 추가했다.

- Long Blink
- Repeated Long Close
- PERCLOS
- Repeated Yawn
- Yawn + Eye Closed
- Head Down
- Head Down + Eye Closed
- Nod
- Blink Frequency
- DRIVE / STOP Mode

`combi_2.py`부터 GPIO LED/Buzzer/Button이 실제 프로그램 구조에 포함되었고, `combi_3_compact.py`는 알고리즘을 변경하지 않고 같은 코드를 압축 정리한 버전이다.

---

### 단계 5 — Raspberry Pi 실시간 성능 개선

```text
combi_4_frame.py
→ combi_5_fps.py
```

`combi_4_frame.py`에서 Frame/FPS를 화면에 표시했고, `combi_5_fps.py`에서 실제 병목을 측정했다.

최종 성능 개선 구조:

```text
Webcam 640×480 MJPG / 30 FPS
        ↓
Frame Read
        ↓
320×240 Resize
        ↓
MediaPipe Inference
```

화면에 다음 정보를 표시하여 병목을 분리했다.

- FPS
- FRAME
- READ ms
- INFER ms

---

### 단계 6 — 경고 동작 및 Calibration UX 개선

```text
combi_6_yawn_drowsy_buzz.py
→ combi_7_calibration_delay.py
→ combi_8_reset_calibration.py
→ combi_9_space_start_calibration.py
```

주요 변화:

1. 하품 중복 Count 방지
2. DROWSY 부저 Continuous ON
3. ACK를 통한 부저 정지
4. Calibration 준비시간 추가
5. `c` Reset/Recalibration 추가
6. 최초 실행 시 Space를 눌러 Calibration 시작

---

### 단계 7 — ACK 기반 DROWSY 상태 복구

```text
combi_10_button_normal_reset.py
→ combi_final_maybe.py
```

초기 ACK:

```text
DROWSY
→ 버튼
→ BUZZ OFF
→ DROWSY 유지
```

개선 후:

```text
DROWSY
→ 버튼
→ BUZZ OFF
→ DROWSY latch / 누적 위험 데이터 Reset
→ NORMAL
```

`combi_final_maybe.py`에서는 Reset 범위를 확대해 ACK 직후 이전 데이터 때문에 다시 WARNING/DROWSY가 발생할 가능성을 줄였다.

> **ACK (Acknowledgement)**  
> 사용자가 외부 물리 버튼 또는 `r` 키를 눌러 경고를 확인했음을 시스템에 전달하는 입력이다.  
> ACK 자체가 졸음을 제거하는 것은 아니며, 버전에 따라 부저 정지, 상태 복귀, Count Reset 등의 동작을 수행한다.

---

### 단계 8 — 반복 졸음 위험도 및 휴식 관리

```text
combi_final_maybe_2.py
→ combi_final_maybe_3.py
```

`combi_final_maybe_2.py`부터 **DROWSY 자체를 이벤트 단위로 기록**하기 시작했다.

```text
1번째 DROWSY + ACK
→ NORMAL

2번째 DROWSY + ACK
→ WARNING

3번째 DROWSY
→ REPEATED DROWSINESS
```

`combi_final_maybe_3.py`에서는 이후 행동까지 확장했다.

```text
REPEATED DROWSINESS
        ↓
정상 조건 지속
        ↓
DROWSY → WARNING → NORMAL
```

그러나 Recovery 과정에서 다시 DROWSY가 발생하면:

```text
REPEATED DROWSINESS
        ↓
추가 DROWSY
        ↓
TAKE A REST / STOP THE DRIVING
        ↓
s 입력
        ↓
STOP MODE + Rest Timer
```

휴식 중 너무 일찍 `d`를 누르면:

```text
NOT ENOUGH REST
→ WARNING
```

충분히 휴식한 뒤 `d`를 누르면:

```text
Count Reset
→ DRIVE MODE
→ NORMAL
```

---

## 4. 현재 최신 파일의 핵심 구조

### `combi_final_maybe_3.py`

현재 ZIP 안에서 가장 발전된 버전으로 판단된다.

현재 포함 기능:

- MediaPipe Face Landmarker
- 개인 Calibration
- EAR / Blink / Long Blink
- PERCLOS
- MAR / Yawn / Repeated Yawn
- Yawn Watch
- Head LEFT/RIGHT/UP/DOWN
- Iris Gaze
- Attention Away
- Head Down
- Head Down + Eye Closed
- Nod
- Face Missing
- DRIVE / STOP Mode
- NORMAL / CAUTION / WARNING / DROWSY / DISTRACTED / SEARCHING / NO DRIVER
- GPIO Green / Yellow / Red LED
- Active Buzzer
- Physical ACK Button
- DROWSY Continuous Buzzer
- DROWSY Event Count
- REPEATED DROWSINESS
- Recovery Timer
- Mandatory Rest
- NOT ENOUGH REST
- CSV Drowsiness Event Log
- 최근 DROWSY Timestamp 3개 화면 표시

### 현재 ZIP 버전의 시연용 시간 설정

```python
REPEATED_RECOVERY_TIME = 30.0
REPEATED_WARNING_START = 15.0
MANDATORY_REST_TIME = 30.0
```

따라서 현재 파일은 실제 적용 시간을 길게 둔 최종 정책 버전이라기보다, **시연과 검증이 가능하도록 시간을 축소한 Prototype 설정**이다.

Recovery 조건도 기존의:

```text
눈 OPEN + HEAD CENTER + GAZE CENTER
```

보다 완화되어 현재는:

```python
head_status == 'CENTER'
and raw_state != 'DROWSY'
```

조건으로 동작한다.

즉 일반 Blink 또는 순간적인 시선 이동만으로 Recovery 시간이 초기화되지 않지만, 실제 DROWSY 이벤트가 발생하면 Recovery가 중단된다.

---

## 5. 파일 분석 시 확인된 특이사항

### `sample.py`

`sample.py`는 다음 구조를 사용한다.

- `tflite_runtime`
- `cvzone.HandTrackingModule`
- `sample.tflite`
- Rock / Paper / Scissors 분류

따라서 웹캠과 TFLite를 사용하는 참고 코드는 맞지만, **DriverSense 졸음/집중도 감지 알고리즘의 직접 후속 버전은 아니다.**

### `combi_2.py → combi_3_compact.py`

두 파일은 Python AST 기준으로 기능적으로 동일하다. 따라서 `combi_3_compact.py`는 새 알고리즘 버전이 아니라 **코드 가독성과 관리 편의를 위한 Compact 버전**으로 분류하는 것이 적절하다.

### 초기 파일들의 날짜

`drowsiness_full*`, `Iris*`, `eye_test.py`, `face_webcam.py`, `test_face.py`의 ZIP metadata 수정시각이 동일하게 기록된 부분이 있어 이 값만으로 개발 시점을 판정하지 않았다. 개발 날짜는 프로젝트 대화 흐름과 기능 의존성을 기준으로 `9/21 초기 단계`로 정리했다.

---

## 6. 한 줄 개발 흐름 요약

```text
Face Landmark
→ EAR 눈감김
→ Yawn + Head
→ Attention + PERCLOS
→ Iris Gaze
→ 통합 State 판단
→ GPIO Hardware
→ FPS 최적화
→ Calibration/Reset UX
→ DROWSY ACK
→ Repeated Drowsiness
→ Recovery / Mandatory Rest
→ Event Log 저장
```

이 흐름으로 정리하면 단순히 기능을 계속 추가한 것이 아니라, **검출 기능 → 복합 판단 → 실시간 최적화 → 하드웨어 경고 → 사용자 ACK → 반복 위험 관리 → 휴식 정책 및 데이터 기록** 순으로 시스템이 발전한 것으로 설명할 수 있다.
