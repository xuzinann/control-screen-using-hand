import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# Screen dimensions
screen_width, screen_height = pyautogui.size()

# Camera setup
cap = cv2.VideoCapture(0)
cam_width, cam_height = 640, 480
cap.set(3, cam_width)
cap.set(4, cam_height)

# Smoothing variables
prev_screen_x, prev_screen_y = 0, 0
curr_screen_x, curr_screen_y = 0, 0
smoothing_factor = 5  # Higher = smoother but more lag

# State variables
last_click_time = 0
click_cooldown = 0.5  # Seconds between clicks
scrolling = False

def is_finger_bent(landmarks, finger_tip_idx, finger_pip_idx):
    """
    Checks if a finger is bent by comparing the y-coordinate of the tip and PIP joint.
    Assumes hand is roughly upright.
    Note: In image coordinates, y increases downwards.
    So if Tip.y > PIP.y, the tip is lower than the knuckle -> Bent.
    """
    return landmarks[finger_tip_idx].y > landmarks[finger_pip_idx].y

def count_fingers_up(landmarks):
    """
    Counts how many fingers are extended (up).
    """
    up_count = 0
    # Thumb: Check if tip is to the left/right of IP joint (depending on hand)
    # For simplicity, let's skip thumb for "up" count or use a simple x-check if needed.
    # But for "Open Hand" vs "Fist", checking 4 fingers is usually enough.
    
    # Index (8), Middle (12), Ring (16), Pinky (20)
    # Tips: 8, 12, 16, 20. PIPs: 6, 10, 14, 18.
    # If Tip.y < PIP.y -> Up
    
    if landmarks[8].y < landmarks[6].y: up_count += 1
    if landmarks[12].y < landmarks[10].y: up_count += 1
    if landmarks[16].y < landmarks[14].y: up_count += 1
    if landmarks[20].y < landmarks[18].y: up_count += 1
    
    return up_count

print("Starting Hand Gesture Mouse...")
print("Gestures:")
print("- Index Finger Up: Move Cursor")
print("- Index Finger Bent: Left Click")
print("- Middle Finger Bent: Right Click")
print("- All 4 Fingers Up (Open Hand): Scroll Mode (Move hand up/down)")
print("Press 'q' to quit.")

try:
    while True:
        success, img = cap.read()
        if not success:
            print("Error: Could not read from webcam. Please check if your webcam is connected and permissions are granted.")
            break

        # Flip image for mirror view
        img = cv2.flip(img, 1)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        results = hands.process(img_rgb)
        
        if results.multi_hand_landmarks:
            for hand_lms in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)
                
                lm_list = hand_lms.landmark
                
                # Coordinates for Index Tip (8)
                x1, y1 = int(lm_list[8].x * cam_width), int(lm_list[8].y * cam_height)
                
                # Check Gestures
                
                # 1. Scroll Mode: All 4 fingers up (Index, Middle, Ring, Pinky)
                # We check if 4 fingers are up.
                fingers_up = count_fingers_up(lm_list)
                
                if fingers_up >= 4:
                    # Scroll Mode
                    # Map y position to scroll
                    # Define a "neutral" zone in the middle of the screen?
                    # Or just scroll based on movement?
                    # Let's try: if hand is in top half -> Scroll Up, bottom half -> Scroll Down
                    # Or relative movement? Relative is better but harder without state.
                    # Let's use Position-based scrolling for simplicity.
                    # If hand y < 0.4 -> Scroll Up. If hand y > 0.6 -> Scroll Down.
                    
                    hand_y = lm_list[9].y # Use Middle Finger MCP (center of hand)
                    
                    if hand_y < 0.4:
                        pyautogui.scroll(20) # Scroll Up
                        cv2.putText(img, "Scrolling UP", (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)
                    elif hand_y > 0.6:
                        pyautogui.scroll(-20) # Scroll Down
                        cv2.putText(img, "Scrolling DOWN", (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)
                    else:
                        cv2.putText(img, "Scroll Mode", (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)
                        
                else:
                    # Cursor Mode
                    
                    # Map Coordinates
                    # Use a frame reduction to reach corners easily
                    frame_r = 100 # Frame reduction
                    
                    # Convert coordinates
                    # x1 is in [0, cam_width], we want to map [frame_r, cam_width-frame_r] to [0, screen_width]
                    
                    x3 = np.interp(x1, (frame_r, cam_width - frame_r), (0, screen_width))
                    y3 = np.interp(y1, (frame_r, cam_height - frame_r), (0, screen_height))
                    
                    # Smoothing
                    curr_screen_x = prev_screen_x + (x3 - prev_screen_x) / smoothing_factor
                    curr_screen_y = prev_screen_y + (y3 - prev_screen_y) / smoothing_factor
                    
                    # Move Mouse
                    # Only move if Index is UP (to avoid jitter when clicking)
                    if not is_finger_bent(lm_list, 8, 6):
                        pyautogui.moveTo(curr_screen_x, curr_screen_y)
                        prev_screen_x, prev_screen_y = curr_screen_x, curr_screen_y
                    
                    # Clicks
                    # Left Click: Index Bent
                    if is_finger_bent(lm_list, 8, 6):
                        if time.time() - last_click_time > click_cooldown:
                            pyautogui.click()
                            last_click_time = time.time()
                            cv2.putText(img, "Left Click", (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, (0, 255, 0), 3)
                            
                    # Right Click: Middle Bent
                    # Note: For this to work, Index should probably be UP? 
                    # Or if Middle is bent, we trigger right click regardless.
                    if is_finger_bent(lm_list, 12, 10):
                         if time.time() - last_click_time > click_cooldown:
                            pyautogui.rightClick()
                            last_click_time = time.time()
                            cv2.putText(img, "Right Click", (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, (0, 0, 255), 3)

        cv2.imshow("Hand Gesture Mouse", img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    pass
finally:
    cap.release()
    cv2.destroyAllWindows()
