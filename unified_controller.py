import cv2
import mediapipe as mp
import pyautogui
import time
import math
import os
import numpy as np
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL
from pynput.mouse import Button, Controller

# ==========================================
# INITIALIZATION & SETUP
# ==========================================

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    model_complexity=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
    max_num_hands=1
)
mp_drawing = mp.solutions.drawing_utils

# Screen dimensions
screen_width, screen_height = pyautogui.size()
mouse = Controller()

# Volume Control Setup
try:
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = interface.QueryInterface(IAudioEndpointVolume)
    min_volume, max_volume, _ = volume.GetVolumeRange()
except Exception as e:
    print("Volume control initialization failed:", e)

# State Variables
current_mode = "CURSOR"  # Default mode
action_text = "Mode: CURSOR CONTROL"
message_display_time = time.time()
last_action_time = 0
cooldown_period = 1.0

# Dragging State
is_dragging = False

# Screenshot State
screenshot_count = 1

# ==========================================
# UTILITY FUNCTIONS
# ==========================================

def get_angle(a, b, c):
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(np.degrees(radians))
    return angle

def get_distance_lm(lm_list, idx1, idx2):
    if len(lm_list) <= max(idx1, idx2): return 0
    (x1, y1) = lm_list[idx1]
    (x2, y2) = lm_list[idx2]
    L = np.hypot(x2 - x1, y2 - y1)
    return np.interp(L, [0, 1], [0, 1000])

def calculate_distance(point1, point2):
    return math.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)

# ==========================================
# MODE HANDLERS
# ==========================================

def handle_cursor_mode(landmarks, landmark_list):
    global last_action_time, action_text, message_display_time
    current_time = time.time()

    index_tip = landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    thumb_index_dist = get_distance_lm(landmark_list, 4, 5)

    # Mouse movement
    if get_distance_lm(landmark_list, 4, 5) < 50 and get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) > 90:
        x = int(index_tip.x * screen_width)
        y = int(index_tip.y / 2 * screen_height)
        pyautogui.moveTo(x, y)

    # Actions with cooldown
    elif current_time - last_action_time > cooldown_period:
        # Left Click
        if (get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) < 50 and
            get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) > 90 and
            thumb_index_dist > 50):
            mouse.press(Button.left)
            mouse.release(Button.left)
            action_text = "Left Click"
            message_display_time = current_time
            last_action_time = current_time

        # Right Click
        elif (get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) < 50 and
              get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) > 90 and
              thumb_index_dist > 50):
            mouse.press(Button.right)
            mouse.release(Button.right)
            action_text = "Right Click"
            message_display_time = current_time
            last_action_time = current_time

        # Double Click
        elif (get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) < 50 and
              get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) < 50 and
              thumb_index_dist > 50):
            pyautogui.doubleClick()
            action_text = "Double Click"
            message_display_time = current_time
            last_action_time = current_time


def handle_scroll_drag_mode(landmarks):
    global is_dragging, action_text, message_display_time
    current_time = time.time()

    index_tip = landmarks[8]
    middle_tip = landmarks[12]
    thumb_tip = landmarks[4]

    dist_scroll = calculate_distance(index_tip, middle_tip)
    dist_drag = calculate_distance(thumb_tip, index_tip)

    if dist_scroll < 0.05:
        scroll_y = int((index_tip.y - 0.5) * 100)
        pyautogui.scroll(-scroll_y)
        action_text = f"Scrolling: {'Up' if scroll_y < 0 else 'Down'}"
        message_display_time = current_time

    elif dist_drag < 0.05:
        x = int(index_tip.x * screen_width)
        y = int(index_tip.y * screen_height)
        if not is_dragging:
            pyautogui.mouseDown(x, y)
            is_dragging = True
        pyautogui.moveTo(x, y)
        action_text = f"Dragging to: {x}, {y}"
        message_display_time = current_time
    else:
        if is_dragging:
            pyautogui.mouseUp()
            is_dragging = False
            action_text = "Drag Released"
            message_display_time = current_time


def handle_volume_mode(landmarks):
    global last_action_time, action_text, message_display_time
    current_time = time.time()

    little_finger_tip = landmarks[mp_hands.HandLandmark.PINKY_TIP]
    thumb_tip = landmarks[mp_hands.HandLandmark.THUMB_TIP]
    wrist = landmarks[mp_hands.HandLandmark.WRIST]

    if current_time - last_action_time > 0.3:
        try:
            current_volume = volume.GetMasterVolumeLevel()
            if little_finger_tip.y < wrist.y:  # Increase Volume
                target_volume = max(min_volume, min(max_volume, current_volume + 0.5))
                volume.SetMasterVolumeLevel(target_volume, None)
                action_text = "Volume Increasing"
                message_display_time = current_time
                last_action_time = current_time
            elif thumb_tip.y < wrist.y:  # Decrease Volume
                target_volume = max(min_volume, min(max_volume, current_volume - 0.5))
                volume.SetMasterVolumeLevel(target_volume, None)
                action_text = "Volume Decreasing"
                message_display_time = current_time
                last_action_time = current_time
        except Exception as e:
            pass


def handle_zoom_mode(landmarks):
    global last_action_time, action_text, message_display_time
    current_time = time.time()

    thumb_tip = landmarks[mp_hands.HandLandmark.THUMB_TIP]
    index_tip = landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    dist = calculate_distance(thumb_tip, index_tip)

    if current_time - last_action_time > 0.5:
        if dist > 0.15:
            pyautogui.hotkey('ctrl', '+')
            action_text = "Zooming In"
            message_display_time = current_time
            last_action_time = current_time
        elif dist < 0.08:
            pyautogui.hotkey('ctrl', '-')
            action_text = "Zooming Out"
            message_display_time = current_time
            last_action_time = current_time


def handle_media_mode(landmarks):
    global last_action_time, action_text, message_display_time
    current_time = time.time()

    index_tip = landmarks[8]
    middle_tip = landmarks[12]
    dist = calculate_distance(index_tip, middle_tip)

    if dist > 0.1 and current_time - last_action_time > 1.0:
        pyautogui.press("space")
        action_text = "Play/Pause Toggled"
        message_display_time = current_time
        last_action_time = current_time


def handle_screenshot_mode(landmarks):
    global last_action_time, action_text, message_display_time, screenshot_count
    current_time = time.time()

    thumb_tip = landmarks[4]
    index_tip = landmarks[8]
    dist = calculate_distance(thumb_tip, index_tip)

    if dist < 0.05 and current_time - last_action_time > 2.0:
        while True:
            filename = f"screenshot_{screenshot_count}.png"
            if not os.path.exists(filename):
                pyautogui.screenshot(filename)
                action_text = f"Screenshot Taken: {filename}"
                screenshot_count += 1
                break
            screenshot_count += 1
        message_display_time = current_time
        last_action_time = current_time


# ==========================================
# MAIN LOOP
# ==========================================

def main():
    global current_mode, action_text, message_display_time
    
    cap = cv2.VideoCapture(0)
    print("Starting Unified Gesture Controller...")
    print("Press the following keys to switch modes:")
    print(" 'C' - Cursor & Clicking Mode")
    print(" 'S' - Scroll & Drag Mode")
    print(" 'V' - Volume Control Mode")
    print(" 'Z' - Zoom In/Out Mode")
    print(" 'M' - Media Play/Pause Mode")
    print(" 'P' - Screenshot Mode")
    print(" 'ESC' - Quit Application")

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb_frame)

            landmark_list = []
            if result.multi_hand_landmarks:
                for hand_landmarks in result.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                    
                    for lm in hand_landmarks.landmark:
                        landmark_list.append((lm.x, lm.y))

                    # Route to the active mode
                    if current_mode == "CURSOR" and len(landmark_list) >= 21:
                        handle_cursor_mode(hand_landmarks.landmark, landmark_list)
                    elif current_mode == "SCROLL_DRAG":
                        handle_scroll_drag_mode(hand_landmarks.landmark)
                    elif current_mode == "VOLUME":
                        handle_volume_mode(hand_landmarks.landmark)
                    elif current_mode == "ZOOM":
                        handle_zoom_mode(hand_landmarks.landmark)
                    elif current_mode == "MEDIA":
                        handle_media_mode(hand_landmarks.landmark)
                    elif current_mode == "SCREENSHOT":
                        handle_screenshot_mode(hand_landmarks.landmark)

            # Display messages
            if time.time() - message_display_time < 2:
                cv2.putText(frame, action_text, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            else:
                cv2.putText(frame, f"Mode: {current_mode}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

            # Key Listener for Mode Switching
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC key
                break
            elif key == ord('c'):
                current_mode = "CURSOR"
                action_text = "Mode Switched: CURSOR"
                message_display_time = time.time()
            elif key == ord('s'):
                current_mode = "SCROLL_DRAG"
                action_text = "Mode Switched: SCROLL_DRAG"
                message_display_time = time.time()
            elif key == ord('v'):
                current_mode = "VOLUME"
                action_text = "Mode Switched: VOLUME"
                message_display_time = time.time()
            elif key == ord('z'):
                current_mode = "ZOOM"
                action_text = "Mode Switched: ZOOM"
                message_display_time = time.time()
            elif key == ord('m'):
                current_mode = "MEDIA"
                action_text = "Mode Switched: MEDIA"
                message_display_time = time.time()
            elif key == ord('p'):
                current_mode = "SCREENSHOT"
                action_text = "Mode Switched: SCREENSHOT"
                message_display_time = time.time()

            cv2.imshow("Unified Gesture Controller", frame)

    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
