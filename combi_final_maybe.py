import cv2
import time
import math
from collections import deque
import mediapipe as mp
HARDWARE_ENABLED = False
GPIO_GREEN_LED = 17
GPIO_YELLOW_LED = 27
GPIO_RED_LED = 22
GPIO_BUZZER = 18
GPIO_BUTTON = 23
if HARDWARE_ENABLED:
    from gpiozero import LED
    from gpiozero import Buzzer
    from gpiozero import Button
    green_led = LED(GPIO_GREEN_LED)
    yellow_led = LED(GPIO_YELLOW_LED)
    red_led = LED(GPIO_RED_LED)
    buzzer_hw = Buzzer(GPIO_BUZZER)
    acknowledge_button = Button(GPIO_BUTTON, pull_up=True, bounce_time=0.05)
else:
    green_led = None
    yellow_led = None
    red_led = None
    buzzer_hw = None
    acknowledge_button = None
LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]
LEFT_IRIS = [468, 469, 470, 471, 472]
RIGHT_IRIS = [473, 474, 475, 476, 477]
LEFT_EYE_LEFT = 33
LEFT_EYE_RIGHT = 133
RIGHT_EYE_LEFT = 362
RIGHT_EYE_RIGHT = 263
MOUTH_LEFT = 78
MOUTH_RIGHT = 308
MOUTH_TOP = 13
MOUTH_BOTTOM = 14
NOSE = 1
LEFT_FACE = 234
RIGHT_FACE = 454
FOREHEAD = 10
CHIN = 152
CALIBRATION_TIME = 5.0
CALIBRATION_DELAY = 5.0
DEFAULT_EAR_THRESHOLD = 0.2
BLINK_MIN_TIME = 0.08
BLINK_MAX_TIME = 0.6
LONG_BLINK_TIME = 0.6
EYE_WARNING_TIME = 1.0
DROWSY_TIME = 2.0
LONG_CLOSE_WINDOW = 30.0
LONG_CLOSE_LIMIT = 3
PERCLOS_WINDOW = 30.0
PERCLOS_ENABLE_TIME = 10.0
PERCLOS_CAUTION = 20.0
PERCLOS_WARNING = 30.0
MAR_THRESHOLD = 0.35
YAWN_TIME = 0.8
YAWN_RESET_THRESHOLD = 0.20
YAWN_RESET_TIME = 0.25
YAWN_WINDOW = 60.0
YAWN_CAUTION_COUNT = 2
YAWN_WARNING_COUNT = 3
YAWN_WATCH_TIME = 10.0
YAWN_WATCH_EYE_TIME = 1.0
HEAD_X_MARGIN = 0.12
HEAD_Y_UP_MARGIN = 0.12
HEAD_Y_DOWN_MARGIN = 0.09
GAZE_X_MARGIN = 0.14
GAZE_Y_MARGIN = 0.04
ATTENTION_CAUTION_TIME = 1.0
DISTRACTED_TIME = 2.0
HEAD_DOWN_CAUTION_TIME = 1.0
HEAD_DOWN_WARNING_TIME = 2.0
DOWN_CLOSED_DROWSY_TIME = 0.8
NOD_WINDOW = 10.0
NOD_CAUTION_COUNT = 2
NOD_DROWSY_COUNT = 3
FACE_SEARCH_TIME = 1.0
NO_DRIVER_TIME = 2.0
BLINK_BASELINE_TIME = 30.0
BLINK_WINDOW = 30.0
BLINK_CAUTION_RATIO = 1.5
BLINK_WARNING_RATIO = 2.0
ALERT_COOLDOWN = 4.0
DROWSY_MIN_HOLD = 2.0
RECOVERY_TIME = 1.0
BUTTON_MUTE_TIME = 3.0
virtual_green = False
virtual_yellow = False
virtual_red = False
virtual_buzzer = False
buzzer_mute_until = 0.0
drowsy_acknowledged = False
current_final_state = 'NORMAL'
ack_normal_requested = False

def distance(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

def clamp(value, min_value, max_value):
    return max(min_value, min(value, max_value))

def calculate_ear(points):
    p1, p2, p3, p4, p5, p6 = points
    vertical1 = distance(p2, p6)
    vertical2 = distance(p3, p5)
    horizontal = distance(p1, p4)
    if horizontal == 0:
        return 0.0
    return (vertical1 + vertical2) / (2.0 * horizontal)

def calculate_mar(landmarks, width, height):
    left = landmarks[MOUTH_LEFT]
    right = landmarks[MOUTH_RIGHT]
    top = landmarks[MOUTH_TOP]
    bottom = landmarks[MOUTH_BOTTOM]
    left_point = (int(left.x * width), int(left.y * height))
    right_point = (int(right.x * width), int(right.y * height))
    top_point = (int(top.x * width), int(top.y * height))
    bottom_point = (int(bottom.x * width), int(bottom.y * height))
    vertical = distance(top_point, bottom_point)
    horizontal = distance(left_point, right_point)
    if horizontal == 0:
        return 0.0
    return vertical / horizontal

def calculate_head_metrics(landmarks):
    nose = landmarks[NOSE]
    left_face = landmarks[LEFT_FACE]
    right_face = landmarks[RIGHT_FACE]
    forehead = landmarks[FOREHEAD]
    chin = landmarks[CHIN]
    face_center_x = (left_face.x + right_face.x) / 2
    face_width = abs(right_face.x - left_face.x)
    face_center_y = (forehead.y + chin.y) / 2
    face_height = abs(chin.y - forehead.y)
    if face_width == 0 or face_height == 0:
        return (0.0, 0.0)
    head_x = (nose.x - face_center_x) / face_width
    head_y = (nose.y - face_center_y) / face_height
    return (head_x, head_y)

def classify_head(head_x, head_y, center_x, center_y):
    if head_x > center_x + HEAD_X_MARGIN:
        return 'RIGHT'
    if head_x < center_x - HEAD_X_MARGIN:
        return 'LEFT'
    if head_y < center_y - HEAD_Y_UP_MARGIN:
        return 'UP'
    if head_y > center_y + HEAD_Y_DOWN_MARGIN:
        return 'DOWN'
    return 'CENTER'

def calculate_iris_center(landmarks, iris_indices):
    x = sum((landmarks[i].x for i in iris_indices)) / len(iris_indices)
    y = sum((landmarks[i].y for i in iris_indices)) / len(iris_indices)
    return (x, y)

def calculate_single_eye_gaze(landmarks, iris_indices, eye_left_idx, eye_right_idx):
    iris_x, iris_y = calculate_iris_center(landmarks, iris_indices)
    left = landmarks[eye_left_idx]
    right = landmarks[eye_right_idx]
    eye_width = abs(right.x - left.x)
    if eye_width == 0:
        return (0.5, 0.0)
    eye_min_x = min(left.x, right.x)
    gaze_x = (iris_x - eye_min_x) / eye_width
    eye_center_y = (left.y + right.y) / 2
    gaze_y = (iris_y - eye_center_y) / eye_width
    return (gaze_x, gaze_y)

def calculate_gaze_metrics(landmarks):
    lx, ly = calculate_single_eye_gaze(landmarks, LEFT_IRIS, LEFT_EYE_LEFT, LEFT_EYE_RIGHT)
    rx, ry = calculate_single_eye_gaze(landmarks, RIGHT_IRIS, RIGHT_EYE_LEFT, RIGHT_EYE_RIGHT)
    gaze_x = (lx + rx) / 2
    gaze_y = (ly + ry) / 2
    return (gaze_x, gaze_y)

def classify_gaze(gaze_x, gaze_y, center_x, center_y):
    if gaze_x < center_x - GAZE_X_MARGIN:
        return 'LEFT'
    if gaze_x > center_x + GAZE_X_MARGIN:
        return 'RIGHT'
    if gaze_y < center_y - GAZE_Y_MARGIN:
        return 'UP'
    if gaze_y > center_y + GAZE_Y_MARGIN:
        return 'DOWN'
    return 'CENTER'

def set_led(state):
    global virtual_green
    global virtual_yellow
    global virtual_red
    virtual_green = False
    virtual_yellow = False
    virtual_red = False
    if state == 'NORMAL':
        virtual_green = True
    elif state in ['CAUTION', 'WARNING', 'SEARCHING']:
        virtual_yellow = True
    elif state in ['DROWSY', 'DISTRACTED', 'NO DRIVER']:
        virtual_red = True
    if HARDWARE_ENABLED:
        green_led.off()
        yellow_led.off()
        red_led.off()
        if virtual_green:
            green_led.on()
        if virtual_yellow:
            yellow_led.on()
        if virtual_red:
            red_led.on()

class BuzzerController:

    def __init__(self):
        self.sequence = []
        self.index = 0
        self.next_change = 0.0
        self.active = False
        self.continuous = False

    def stop(self):
        global virtual_buzzer
        self.sequence = []
        self.index = 0
        self.active = False
        self.continuous = False
        virtual_buzzer = False
        if HARDWARE_ENABLED and buzzer_hw is not None:
            buzzer_hw.off()

    def output(self, on):
        global virtual_buzzer
        virtual_buzzer = on
        if HARDWARE_ENABLED and buzzer_hw is not None:
            if on:
                buzzer_hw.on()
            else:
                buzzer_hw.off()

    def continuous_on(self):
        self.sequence = []
        self.index = 0
        self.active = False
        self.continuous = True
        self.output(True)

    def play(self, pattern, now):
        self.continuous = False
        if pattern == 'SHORT':
            sequence = [(True, 0.15), (False, 0.1)]
        elif pattern == 'DOUBLE':
            sequence = [(True, 0.15), (False, 0.15), (True, 0.15), (False, 0.1)]
        elif pattern == 'STRONG':
            sequence = [(True, 0.5), (False, 0.15), (True, 0.5), (False, 0.1)]
        elif pattern == 'DISTRACTED':
            sequence = [(True, 0.2), (False, 0.4), (True, 0.2), (False, 0.1)]
        elif pattern == 'LONG':
            sequence = [(True, 1.0), (False, 0.1)]
        else:
            return
        self.sequence = sequence
        self.index = 0
        self.active = True
        state, duration = self.sequence[0]
        self.output(state)
        self.next_change = now + duration

    def update(self, now):
        if self.continuous:
            return
        if not self.active:
            return
        if now < self.next_change:
            return
        self.index += 1
        if self.index >= len(self.sequence):
            self.stop()
            return
        state, duration = self.sequence[self.index]
        self.output(state)
        self.next_change = now + duration
buzzer_controller = BuzzerController()
last_alert_time = {}

def alert_once(key, pattern, now):
    global buzzer_mute_until
    if now < buzzer_mute_until:
        return
    previous = last_alert_time.get(key, 0)
    if now - previous >= ALERT_COOLDOWN:
        buzzer_controller.play(pattern, now)
        last_alert_time[key] = now

def acknowledge_alert():
    global buzzer_mute_until, drowsy_acknowledged, ack_normal_requested
    now = time.time()
    if current_final_state == 'DROWSY':
        drowsy_acknowledged = True
        ack_normal_requested = True
        buzzer_controller.stop()
        print('[ACK] DROWSY -> NORMAL, counts reset')
    else:
        buzzer_mute_until = now + BUTTON_MUTE_TIME
        buzzer_controller.stop()
        print('[ACK] Alert muted')
if HARDWARE_ENABLED:
    acknowledge_button.when_pressed = acknowledge_alert

def draw_virtual_hardware(frame):
    cv2.circle(frame, (470, 400), 12, (0, 255, 0) if virtual_green else (50, 50, 50), -1)
    cv2.putText(frame, 'G', (465, 405), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    cv2.circle(frame, (510, 400), 12, (0, 255, 255) if virtual_yellow else (50, 50, 50), -1)
    cv2.putText(frame, 'Y', (505, 405), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    cv2.circle(frame, (550, 400), 12, (0, 0, 255) if virtual_red else (50, 50, 50), -1)
    cv2.putText(frame, 'R', (545, 405), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    cv2.putText(frame, 'BUZZ: ON' if virtual_buzzer else 'BUZZ: OFF', (470, 435), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255) if virtual_buzzer else (200, 200, 200), 2)
BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode
model_path = 'models/face_landmarker.task'
options = FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=model_path), running_mode=RunningMode.VIDEO, num_faces=1, min_face_detection_confidence=0.5, min_face_presence_confidence=0.5, min_tracking_confidence=0.5)
cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

print("WIDTH :", cap.get(cv2.CAP_PROP_FRAME_WIDTH))
print("HEIGHT:", cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
print("FPS   :", cap.get(cv2.CAP_PROP_FPS))

fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))
codec = "".join([
    chr(fourcc & 0xFF),
    chr((fourcc >> 8) & 0xFF),
    chr((fourcc >> 16) & 0xFF),
    chr((fourcc >> 24) & 0xFF)
])
print("FOURCC:", codec)

if not cap.isOpened():
    print('Webcam open failed')
    exit()
DRIVE_MODE = True
calibration_ear = []
calibration_head_x = []
calibration_head_y = []
calibration_gaze_x = []
calibration_gaze_y = []
calibration_elapsed = 0.0
previous_calibration_time = time.time()
with FaceLandmarker.create_from_options(options) as landmarker:
    first_start = True
    while True:
        calibration_ear = []
        calibration_head_x = []
        calibration_head_y = []
        calibration_gaze_x = []
        calibration_gaze_y = []
        calibration_elapsed = 0.0
        previous_calibration_time = time.time()
        reset_requested = False
        quit_requested = False

        if first_start:
            while True:
                ret, frame = cap.read()
                if not ret:
                    continue
                frame = cv2.flip(frame, 1)
                cv2.putText(frame, 'READY FOR CALIBRATION', (20, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (0, 255, 255), 2)
                cv2.putText(frame, 'LOOK STRAIGHT / EYES OPEN', (20, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
                cv2.putText(frame, 'PRESS SPACE TO START', (20, 135), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                cv2.imshow('DriverSense', frame)
                key = cv2.waitKey(1) & 255
                if key == ord('q'):
                    cap.release()
                    cv2.destroyAllWindows()
                    exit()
                elif key == ord(' '):
                    break

        previous_calibration_time = time.time()
        while calibration_elapsed < CALIBRATION_TIME:
            read_start = time.perf_counter()
            ret, frame = cap.read()
            read_ms = (time.perf_counter() - read_start) * 1000
            if not ret:
                continue
            now = time.time()
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            timestamp_ms = int(time.monotonic() * 1000)
            infer_start = time.perf_counter()
            result = landmarker.detect_for_video(mp_image, timestamp_ms)
            infer_ms = (time.perf_counter() - infer_start) * 1000
            if result.face_landmarks:
                landmarks = result.face_landmarks[0]
                h, w, _ = frame.shape
                left_points = []
                right_points = []
                for idx in LEFT_EYE:
                    lm = landmarks[idx]
                    left_points.append((int(lm.x * w), int(lm.y * h)))
                for idx in RIGHT_EYE:
                    lm = landmarks[idx]
                    right_points.append((int(lm.x * w), int(lm.y * h)))
                left_ear = calculate_ear(left_points)
                right_ear = calculate_ear(right_points)
                ear = (left_ear + right_ear) / 2
                head_x, head_y = calculate_head_metrics(landmarks)
                if len(landmarks) > 477:
                    gaze_x, gaze_y = calculate_gaze_metrics(landmarks)
                else:
                    gaze_x = 0.5
                    gaze_y = -0.087
                calibration_ear.append(ear)
                calibration_head_x.append(head_x)
                calibration_head_y.append(head_y)
                calibration_gaze_x.append(gaze_x)
                calibration_gaze_y.append(gaze_y)
                dt = now - previous_calibration_time
                calibration_elapsed += dt
            previous_calibration_time = now
            remaining = max(0, CALIBRATION_TIME - calibration_elapsed)
            cv2.putText(frame, 'CALIBRATING...', (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)
            cv2.putText(frame, 'LOOK STRAIGHT / EYES OPEN', (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
            cv2.putText(frame, f'{remaining:.1f}s', (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.imshow('DriverSense', frame)
            if cv2.waitKey(1) & 255 == ord('q'):
                cap.release()
                cv2.destroyAllWindows()
                exit()
        if calibration_ear:
            EAR_BASELINE = sum(calibration_ear) / len(calibration_ear)
            EAR_THRESHOLD = clamp(EAR_BASELINE * 0.55, 0.16, 0.22)
            HEAD_X_CENTER = sum(calibration_head_x) / len(calibration_head_x)
            HEAD_Y_CENTER = sum(calibration_head_y) / len(calibration_head_y)
            GAZE_X_CENTER = sum(calibration_gaze_x) / len(calibration_gaze_x)
            GAZE_Y_CENTER = sum(calibration_gaze_y) / len(calibration_gaze_y)
        else:
            EAR_THRESHOLD = DEFAULT_EAR_THRESHOLD
            HEAD_X_CENTER = 0.0
            HEAD_Y_CENTER = 0.07
            GAZE_X_CENTER = 0.5
            GAZE_Y_CENTER = -0.087
        print('Calibration complete')
        print('EAR threshold:', EAR_THRESHOLD)
        print('Head center:', HEAD_X_CENTER, HEAD_Y_CENTER)
        print('Gaze center:', GAZE_X_CENTER, GAZE_Y_CENTER)
        first_start = False
        eye_closed_start = None
        was_eye_closed = False
        yawn_open_start = None
        yawn_active = False
        yawn_reset_start = None
        yawn_watch_until = 0.0
        attention_away_start = None
        head_down_start = None
        down_closed_start = None
        face_missing_start = None
        blink_times = deque()
        long_close_times = deque()
        yawn_times = deque()
        nod_times = deque()
        previous_head_status = 'CENTER'
        nod_down_start = None
        perclos_data = deque()
        previous_perclos_time = None
        valid_runtime = 0.0
        blink_baseline_start = time.time()
        blink_baseline_30s = None
        drowsy_latched = False
        drowsy_hold_until = 0.0
        recovery_start = None
        frame_count = 0
        fps = 0.0
        fps_frame_count = 0
        fps_start = time.time()
        while True:
            read_start = time.perf_counter()
            ret, frame = cap.read()
            read_ms = (time.perf_counter() - read_start) * 1000

            if not ret:
                print('Frame read failed')
                break
            now = time.time()

            if ack_normal_requested:
                buzzer_controller.stop()

                drowsy_latched = False
                drowsy_hold_until = 0.0
                recovery_start = None
                drowsy_acknowledged = False

                eye_closed_start = None
                was_eye_closed = False
                yawn_open_start = None
                yawn_active = False
                yawn_reset_start = None
                yawn_watch_until = 0.0
                attention_away_start = None
                head_down_start = None
                down_closed_start = None
                face_missing_start = None
                previous_head_status = 'CENTER'
                nod_down_start = None

                blink_times.clear()
                long_close_times.clear()
                yawn_times.clear()
                nod_times.clear()
                perclos_data.clear()
                previous_perclos_time = None
                valid_runtime = 0.0

                current_final_state = 'NORMAL'
                set_led('NORMAL')

                ack_normal_requested = False

            frame_count += 1
            fps_frame_count += 1
            fps_elapsed = now - fps_start
            if fps_elapsed >= 1.0:
                fps = fps_frame_count / fps_elapsed
                fps_frame_count = 0
                fps_start = now
            buzzer_controller.update(now)
            frame = cv2.flip(frame, 1)
            small_frame = cv2.resize(frame, (320, 240))
            rgb = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            timestamp_ms = int(time.monotonic() * 1000)
            infer_start = time.perf_counter()
            result = landmarker.detect_for_video(mp_image, timestamp_ms)
            infer_ms = (time.perf_counter() - infer_start) * 1000
            if result.face_landmarks:
                face_missing_start = None
                landmarks = result.face_landmarks[0]
                h, w, _ = frame.shape
                left_points = []
                right_points = []
                for idx in LEFT_EYE:
                    lm = landmarks[idx]
                    left_points.append((int(lm.x * w), int(lm.y * h)))
                for idx in RIGHT_EYE:
                    lm = landmarks[idx]
                    right_points.append((int(lm.x * w), int(lm.y * h)))
                left_ear = calculate_ear(left_points)
                right_ear = calculate_ear(right_points)
                left_closed = left_ear < EAR_THRESHOLD
                right_closed = right_ear < EAR_THRESHOLD
                eye_closed = left_closed and right_closed
                if previous_perclos_time is None:
                    previous_perclos_time = now
                else:
                    dt = now - previous_perclos_time
                    previous_perclos_time = now
                    valid_runtime += dt
                    closed_dt = dt if eye_closed else 0.0
                    perclos_data.append((now, dt, closed_dt))
                while perclos_data and now - perclos_data[0][0] > PERCLOS_WINDOW:
                    perclos_data.popleft()
                total_time = sum((x[1] for x in perclos_data))
                closed_window = sum((x[2] for x in perclos_data))
                if total_time > 0:
                    perclos = closed_window / total_time * 100
                else:
                    perclos = 0.0
                if eye_closed:
                    if eye_closed_start is None:
                        eye_closed_start = now
                    eye_closed_duration = now - eye_closed_start
                else:
                    eye_closed_duration = 0.0
                    if was_eye_closed and eye_closed_start is not None:
                        duration = now - eye_closed_start
                        if BLINK_MIN_TIME <= duration <= BLINK_MAX_TIME:
                            blink_times.append(now)
                        if duration >= EYE_WARNING_TIME:
                            long_close_times.append(now)
                    eye_closed_start = None
                was_eye_closed = eye_closed
                while blink_times and now - blink_times[0] > BLINK_WINDOW:
                    blink_times.popleft()
                while long_close_times and now - long_close_times[0] > LONG_CLOSE_WINDOW:
                    long_close_times.popleft()
                while yawn_times and now - yawn_times[0] > YAWN_WINDOW:
                    yawn_times.popleft()
                while nod_times and now - nod_times[0] > NOD_WINDOW:
                    nod_times.popleft()
                if blink_baseline_30s is None and now - blink_baseline_start >= BLINK_BASELINE_TIME:
                    blink_baseline_30s = max(3, len(blink_times))
                blink_ratio = 1.0
                if blink_baseline_30s is not None:
                    blink_ratio = len(blink_times) / blink_baseline_30s
                mar = calculate_mar(landmarks, w, h)
                if not yawn_active:
                    if mar > MAR_THRESHOLD:
                        if yawn_open_start is None:
                            yawn_open_start = now
                        if now - yawn_open_start >= YAWN_TIME:
                            yawn_active = True
                            yawn_reset_start = None
                            yawn_times.append(now)
                            yawn_watch_until = now + YAWN_WATCH_TIME
                            alert_once('YAWN', 'SHORT', now)
                    else:
                        yawn_open_start = None
                else:
                    if mar < YAWN_RESET_THRESHOLD:
                        if yawn_reset_start is None:
                            yawn_reset_start = now
                        elif now - yawn_reset_start >= YAWN_RESET_TIME:
                            yawn_active = False
                            yawn_open_start = None
                            yawn_reset_start = None
                    else:
                        yawn_reset_start = None
                head_x, head_y = calculate_head_metrics(landmarks)
                head_status = classify_head(head_x, head_y, HEAD_X_CENTER, HEAD_Y_CENTER)
                if not eye_closed and len(landmarks) > 477:
                    gaze_x, gaze_y = calculate_gaze_metrics(landmarks)
                    gaze_status = classify_gaze(gaze_x, gaze_y, GAZE_X_CENTER, GAZE_Y_CENTER)
                else:
                    gaze_status = 'CLOSED'
                if head_status == 'DOWN':
                    if head_down_start is None:
                        head_down_start = now
                    head_down_duration = now - head_down_start
                else:
                    head_down_start = None
                    head_down_duration = 0.0
                if head_status == 'DOWN' and eye_closed:
                    if down_closed_start is None:
                        down_closed_start = now
                    down_closed_duration = now - down_closed_start
                else:
                    down_closed_start = None
                    down_closed_duration = 0.0
                if previous_head_status != 'DOWN' and head_status == 'DOWN':
                    nod_down_start = now
                if previous_head_status == 'DOWN' and head_status == 'CENTER' and (nod_down_start is not None):
                    if now - nod_down_start <= 3.0:
                        nod_times.append(now)
                    nod_down_start = None
                previous_head_status = head_status
                attention_away = False
                if DRIVE_MODE:
                    if head_status != 'CENTER' or (not eye_closed and gaze_status != 'CENTER'):
                        attention_away = True
                if attention_away:
                    if attention_away_start is None:
                        attention_away_start = now
                    attention_away_duration = now - attention_away_start
                else:
                    attention_away_start = None
                    attention_away_duration = 0.0
                yawn_watch_active = now < yawn_watch_until
                yawn_after_eye_drowsy = yawn_watch_active and eye_closed_duration >= YAWN_WATCH_EYE_TIME
                drowsy_reasons = []
                warning_reasons = []
                caution_reasons = []
                if eye_closed_duration >= DROWSY_TIME:
                    drowsy_reasons.append('EYE CLOSED 2s')
                elif eye_closed_duration >= EYE_WARNING_TIME:
                    warning_reasons.append('EYE CLOSED 1s')
                elif eye_closed_duration >= LONG_BLINK_TIME:
                    caution_reasons.append('LONG BLINK')
                if len(long_close_times) >= LONG_CLOSE_LIMIT:
                    drowsy_reasons.append('REPEATED LONG CLOSE')
                if valid_runtime >= PERCLOS_ENABLE_TIME:
                    if perclos >= PERCLOS_WARNING:
                        warning_reasons.append('HIGH PERCLOS')
                    elif perclos >= PERCLOS_CAUTION:
                        caution_reasons.append('PERCLOS')
                if len(yawn_times) >= YAWN_WARNING_COUNT:
                    warning_reasons.append('REPEATED YAWN')
                elif len(yawn_times) >= YAWN_CAUTION_COUNT:
                    caution_reasons.append('YAWN COUNT')
                if yawn_after_eye_drowsy:
                    drowsy_reasons.append('YAWN + CLOSED EYE')
                if head_down_duration >= HEAD_DOWN_WARNING_TIME:
                    warning_reasons.append('HEAD DOWN')
                elif head_down_duration >= HEAD_DOWN_CAUTION_TIME:
                    caution_reasons.append('HEAD DOWN')
                if down_closed_duration >= DOWN_CLOSED_DROWSY_TIME:
                    drowsy_reasons.append('DOWN + CLOSED')
                if len(nod_times) >= NOD_DROWSY_COUNT:
                    drowsy_reasons.append('NODDING')
                elif len(nod_times) >= NOD_CAUTION_COUNT:
                    caution_reasons.append('NOD')
                if blink_baseline_30s is not None:
                    if blink_ratio >= BLINK_WARNING_RATIO:
                        warning_reasons.append('BLINK RATE')
                    elif blink_ratio >= BLINK_CAUTION_RATIO:
                        caution_reasons.append('BLINK RATE')
                distracted = False
                if DRIVE_MODE:
                    if attention_away_duration >= DISTRACTED_TIME:
                        distracted = True
                    elif attention_away_duration >= ATTENTION_CAUTION_TIME:
                        caution_reasons.append('ATTENTION AWAY')
                risk_score = len(caution_reasons) + len(warning_reasons) * 2 + len(drowsy_reasons) * 3
                if drowsy_reasons:
                    raw_state = 'DROWSY'
                elif distracted:
                    raw_state = 'DISTRACTED'
                elif warning_reasons or risk_score >= 3:
                    raw_state = 'WARNING'
                elif caution_reasons:
                    raw_state = 'CAUTION'
                else:
                    raw_state = 'NORMAL'
                if raw_state == 'DROWSY':
                    drowsy_latched = True
                    drowsy_hold_until = now + DROWSY_MIN_HOLD
                    recovery_start = None
                if drowsy_latched:
                    safe_now = not eye_closed and head_status == 'CENTER' and (gaze_status == 'CENTER')
                    if now < drowsy_hold_until:
                        final_state = 'DROWSY'
                    elif safe_now:
                        if recovery_start is None:
                            recovery_start = now
                        if now - recovery_start >= RECOVERY_TIME:
                            drowsy_latched = False
                            recovery_start = None
                            final_state = raw_state
                        else:
                            final_state = 'DROWSY'
                    else:
                        recovery_start = None
                        final_state = 'DROWSY'
                else:
                    final_state = raw_state
                current_final_state = final_state
                set_led(final_state)
                if final_state == 'DROWSY':
                    if not drowsy_acknowledged:
                        if not buzzer_controller.continuous:
                            buzzer_controller.continuous_on()
                    elif buzzer_controller.continuous:
                        buzzer_controller.stop()
                else:
                    if buzzer_controller.continuous:
                        buzzer_controller.stop()
                    drowsy_acknowledged = False
                    if final_state == 'WARNING':
                        alert_once('WARNING', 'DOUBLE', now)
                    elif final_state == 'DISTRACTED':
                        alert_once('DISTRACTED', 'DISTRACTED', now)
                color = (0, 255, 0)
                if final_state == 'CAUTION':
                    color = (0, 255, 255)
                elif final_state == 'WARNING':
                    color = (0, 165, 255)
                elif final_state in ['DROWSY', 'DISTRACTED']:
                    color = (0, 0, 255)
                cv2.putText(frame, f'STATE: {final_state}', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 3)
                cv2.putText(frame, 'MODE: DRIVE' if DRIVE_MODE else 'MODE: STOP', (20, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(frame, f'EAR L/R: {left_ear:.2f}/{right_ear:.2f}', (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 1)
                cv2.putText(frame, f'Blink30: {len(blink_times)}', (20, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
                cv2.putText(frame, f'PERCLOS: {perclos:.1f}%', (20, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
                cv2.putText(frame, f'Yawn60: {len(yawn_times)}', (20, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 1)
                cv2.putText(frame, f'HEAD: {head_status}', (390, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                cv2.putText(frame, f'GAZE: {gaze_status}', (390, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                cv2.putText(frame, f'NOD10: {len(nod_times)}', (390, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
                cv2.putText(frame, f'CLOSED: {eye_closed_duration:.1f}s', (390, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255) if eye_closed else (255, 255, 255), 2)
                if yawn_watch_active:
                    cv2.putText(frame, f'YAWN WATCH: {yawn_watch_until - now:.1f}s', (360, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 165, 255), 2)
                reason = ''
                if drowsy_reasons:
                    reason = drowsy_reasons[0]
                elif warning_reasons:
                    reason = warning_reasons[0]
                elif caution_reasons:
                    reason = caution_reasons[0]
                if reason:
                    cv2.putText(frame, f'REASON: {reason}', (20, 235), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)
            else:
                previous_perclos_time = None
                attention_away_start = None
                head_down_start = None
                down_closed_start = None
                if face_missing_start is None:
                    face_missing_start = now
                missing_time = now - face_missing_start
                if missing_time >= NO_DRIVER_TIME:
                    final_state = 'NO DRIVER'
                    set_led(final_state)
                    alert_once('NO DRIVER', 'LONG', now)
                elif missing_time >= FACE_SEARCH_TIME:
                    final_state = 'SEARCHING'
                    set_led(final_state)
                else:
                    final_state = 'NORMAL'
                    set_led(final_state)
                current_final_state = final_state
                if buzzer_controller.continuous:
                    buzzer_controller.stop()
                drowsy_acknowledged = False
                cv2.putText(frame, f'STATE: {final_state}', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255) if final_state == 'NO DRIVER' else (0, 255, 255), 3)
                cv2.putText(frame, f'Face Missing: {missing_time:.1f}s', (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
            cv2.putText(frame, f'FRAME: {frame_count}', (20, 270), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
            cv2.putText(frame, f'FPS: {fps:.1f}', (20, 300), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)

            cv2.putText(frame, f'INFER: {infer_ms:.0f} ms',
                        (20, 330),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        (255, 255, 255),
                        1)
            cv2.putText(frame, f'READ: {read_ms:.0f} ms',
                        (20, 360),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        (255, 255, 255),
                        1)
            draw_virtual_hardware(frame)
            cv2.imshow('DriverSense', frame)
            key = cv2.waitKey(1) & 255
            if key == ord('q'):
                quit_requested = True
                break
            elif key == ord('d'):
                DRIVE_MODE = True
            elif key == ord('s'):
                DRIVE_MODE = False
            elif key == ord('r'):
                acknowledge_alert()
            elif key == ord('c'):
                reset_requested = True
                break
        if reset_requested:
            buzzer_controller.stop()
            set_led('NORMAL')
            last_alert_time.clear()
            drowsy_acknowledged = False
            current_final_state = 'NORMAL'
            print('[RESET] Restarting calibration immediately')
            continue
        if quit_requested:
            break
buzzer_controller.stop()
if HARDWARE_ENABLED:
    green_led.off()
    yellow_led.off()
    red_led.off()
    green_led.close()
    yellow_led.close()
    red_led.close()
    buzzer_hw.close()
    acknowledge_button.close()
cap.release()
cv2.destroyAllWindows()
