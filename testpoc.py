import cv2
import mediapipe as mp
import time
import numpy as np
import pyttsx3
from collections import deque
import threading
import pygame
import random

engine = pyttsx3.init()
engine.setProperty('rate', 150)  # Adjust speech rate for faster feedback

mpPose = mp.solutions.pose
pose = mpPose.Pose(static_image_mode=False, model_complexity=1, smooth_landmarks=True, min_detection_confidence=0.5, min_tracking_confidence=0.5,enable_segmentation=True)
mpDraw = mp.solutions.drawing_utils
# def countdown(img, seconds):
#   for i in range(seconds, 0, -1):
#     ret, frame = cap.read()  # Read a new frame each iteration
#     if not ret:
#       break  # Exit the loop if frame reading fails
#     frame = cv2.flip(frame, 1)  # Mirror the image
#     cv2.putText(frame, f"Starting in {i} seconds...", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#     cv2.imshow("Workout Monitor", frame)
#     cv2.waitKey(1)  # Display for a short time
#     time.sleep(1)  # Wait for 1 second before next iteration
#   cv2.putText(frame, "Go!", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#   cv2.imshow("Workout Monitor", frame)
#   cv2.waitKey(1)

def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    return 360 - angle if angle > 180.0 else angle

class FeedbackSystem:
    def __init__(self):
        self.last_feedback_time = 0
        self.cooldown = 3  # seconds
        self.angle_buffer_size = 3  # Reduced buffer size
        self.angle_buffers = {}

    def update_angle(self, name, angle):
        if name not in self.angle_buffers:
            self.angle_buffers[name] = deque(maxlen=self.angle_buffer_size)
        self.angle_buffers[name].append(angle)

    def get_average_angle(self, name):
        return sum(self.angle_buffers.get(name, [])) / len(self.angle_buffers.get(name, [1]))

    def speak_feedback(self, feedback):
        """This method will run in a separate thread to avoid blocking the video."""
        engine.say(feedback)
        engine.runAndWait()

    def give_feedback(self, feedback):
        current_time = time.time()
        if current_time - self.last_feedback_time > self.cooldown:
            threading.Thread(target=self.speak_feedback, args=(feedback,), daemon=True).start()
            self.last_feedback_time = current_time

    def get_right_elbow_shoulder_hip_angle(self):
        return self.get_average_angle("right_elbow_shoulder_hip")

    def check_pose(self):
        left_hip_knee_ankle = self.get_average_angle("left_hip_knee_ankle")
        right_hip_knee_ankle = self.get_average_angle("right_hip_knee_ankle")
        knee_spread = self.get_average_angle("knee_spread")
        left_elbow_shoulder_hip = self.get_average_angle("left_elbow_shoulder_hip")
        right_elbow_shoulder_hip = self.get_average_angle("right_elbow_shoulder_hip")

        if left_hip_knee_ankle < 160 or right_hip_knee_ankle < 160:
            return "Stand up straight"
        if knee_spread < 170 or knee_spread > 200:
            return "Adjust your stance width"
        if left_elbow_shoulder_hip < 3 or right_elbow_shoulder_hip < 3:
            return "Keep your arms slightly away from your body"
        if left_elbow_shoulder_hip > 12 or right_elbow_shoulder_hip > 12:
            return "Bring your arms closer to your body"
        return "Ready to start"

    def check_curl(self, phase):
        left_curl = self.get_average_angle("left_curl")
        right_curl = self.get_average_angle("right_curl")

        if phase == "up" and (left_curl > 60 or right_curl > 60):
            return "Curl your arms up"
        elif phase == "down" and (left_curl < 150 or right_curl < 150):
            return "Now, Lower your arms"
        return None

feedback_system = FeedbackSystem()
pygame.mixer.init()

def play_workout_music(music_file):
    """Plays workout music in the background."""
    pygame.mixer.music.set_volume(0.4)
    pygame.mixer.music.load(music_file)
    pygame.mixer.music.play(-1)  # -1 plays the music on a loop

cap = cv2.VideoCapture(0)
# cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)  # Reduced resolution
# cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    print("Error: Could not open camera.")
    exit()
ret, first_frame = cap.read()
if not ret:
    print("Error: Could not read from camera.")
    exit()
h, w, _ = first_frame.shape
progress_bar_color = (0, 255, 0)  # Green
progress_bar_thickness = 10
progress_bar_height = 20
max_reps = 10

# Workout duration (in seconds)
workout_duration = 60  # 1 minute

def start_stream_with_timer(seconds):
  start_time = time.time()
  while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
      break

    # ... (rest of your frame processing)

    elapsed_time = time.time() - start_time
    timer_text = f"Starting in {seconds - elapsed_time:.0f} seconds..." if elapsed_time < seconds else "Go!"
    cv2.putText(frame, timer_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    cv2.imshow("Workout Monitor", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
      break

    if elapsed_time >= seconds:
      break


motivation_phrases = [
    "You're doing great! Keep going!",
    "Feel the burn! One more rep!",
    "Almost there! You're crushing it!"
]


# Start the stream with a 5-second timer
start_stream_with_timer(5)

play_workout_music("gym-phonk-187854.mp3")

pTime = 0
curl_phase = "down"
rep_count = 0
state = "setup"
last_motivation_time = 0 

start_time = time.time()  # Start the workout timer

while cap.isOpened():
    success, img = cap.read()
    if not success:
        break

    # img = cv2.flip(img, 1)  # Mirror the image
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
    results = pose.process(mp_image)

    if results.pose_landmarks:
        landmarks = results.pose_landmarks.landmark
        
        # Calculate and update all relevant angles
        left_hip = [landmarks[mpPose.PoseLandmark.LEFT_HIP.value].x, landmarks[mpPose.PoseLandmark.LEFT_HIP.value].y]
        left_knee = [landmarks[mpPose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mpPose.PoseLandmark.LEFT_KNEE.value].y]
        left_ankle = [landmarks[mpPose.PoseLandmark.LEFT_ANKLE.value].x, landmarks[mpPose.PoseLandmark.LEFT_ANKLE.value].y]
        feedback_system.update_angle("left_hip_knee_ankle", calculate_angle(left_hip, left_knee, left_ankle))

        right_hip = [landmarks[mpPose.PoseLandmark.RIGHT_HIP.value].x, landmarks[mpPose.PoseLandmark.RIGHT_HIP.value].y]
        right_knee = [landmarks[mpPose.PoseLandmark.RIGHT_KNEE.value].x, landmarks[mpPose.PoseLandmark.RIGHT_KNEE.value].y]
        right_ankle = [landmarks[mpPose.PoseLandmark.RIGHT_ANKLE.value].x, landmarks[mpPose.PoseLandmark.RIGHT_ANKLE.value].y]
        feedback_system.update_angle("right_hip_knee_ankle", calculate_angle(right_hip, right_knee, right_ankle))

        feedback_system.update_angle("knee_spread", calculate_angle(left_knee, left_hip, right_hip) + calculate_angle(right_knee, right_hip, left_hip))

        left_shoulder = [landmarks[mpPose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mpPose.PoseLandmark.LEFT_SHOULDER.value].y]
        left_elbow = [landmarks[mpPose.PoseLandmark.LEFT_ELBOW.value].x, landmarks[mpPose.PoseLandmark.LEFT_ELBOW.value].y]
        feedback_system.update_angle("left_elbow_shoulder_hip", calculate_angle(left_elbow, left_shoulder, left_hip))

        right_shoulder = [landmarks[mpPose.PoseLandmark.RIGHT_SHOULDER.value].x, landmarks[mpPose.PoseLandmark.RIGHT_SHOULDER.value].y]
        right_elbow = [landmarks[mpPose.PoseLandmark.RIGHT_ELBOW.value].x, landmarks[mpPose.PoseLandmark.RIGHT_ELBOW.value].y]
        feedback_system.update_angle("right_elbow_shoulder_hip", calculate_angle(right_elbow, right_shoulder, right_hip))

        left_wrist = [landmarks[mpPose.PoseLandmark.LEFT_WRIST.value].x, landmarks[mpPose.PoseLandmark.LEFT_WRIST.value].y]
        right_wrist = [landmarks[mpPose.PoseLandmark.RIGHT_WRIST.value].x, landmarks[mpPose.PoseLandmark.RIGHT_WRIST.value].y]
        feedback_system.update_angle("left_curl", calculate_angle(left_shoulder, left_elbow, left_wrist))
        feedback_system.update_angle("right_curl", calculate_angle(right_shoulder, right_elbow, right_wrist))
        

        elapsed_time = time.time() - start_time
        timer_text = f"Time: {int(elapsed_time // 60):02d}:{int(elapsed_time % 60):02d}"
        cv2.putText(img, timer_text, (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
        
        # Progress Bar 
        progress_bar_width = int((rep_count / max_reps) * 600)  # Adjust width based on reps
        cv2.rectangle(img, (10, 150), (progress_bar_width + 10, 150 + progress_bar_height), progress_bar_color, progress_bar_thickness)

        if state == "setup":
            angle = feedback_system.get_right_elbow_shoulder_hip_angle()
            cv2.putText(img, f"Right Elbow-Shoulder-Hip Angle: {angle:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            
            # Draw the angle on the image
            h, w, c = img.shape

            right_elbow_px = (int(right_elbow[0] * w), int(right_elbow[1] * h))
            right_shoulder_px = (int(right_shoulder[0] * w), int(right_shoulder[1] * h))
            right_hip_px = (int(right_hip[0] * w), int(right_hip[1] * h))
            
            cv2.line(img, right_elbow_px, right_shoulder_px, (255, 255, 0), 3)
            cv2.line(img, right_shoulder_px, right_hip_px, (255, 255, 0), 3)
            cv2.circle(img, right_shoulder_px, 5, (0, 0, 255), cv2.FILLED)
            cv2.putText(img, f"{angle:.2f}", right_shoulder_px, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
        
        if state == "setup":
            pose_feedback = feedback_system.check_pose()
            feedback_system.give_feedback(pose_feedback)
            if pose_feedback == "Ready to start":
                state = "exercise"
                feedback_system.give_feedback("Begin your bicep curls")
                last_motivation_time = time.time()
        
        elif state == "exercise":
            # Determine curl phase and count reps
            left_curl = feedback_system.get_average_angle("left_curl")
            right_curl = feedback_system.get_average_angle("right_curl")
            if curl_phase == "down" and (left_curl < 90 or right_curl < 90):
                curl_phase = "up"
                rep_count += 1
                feedback_system.give_feedback(f"Rep {rep_count}")
            elif curl_phase == "up" and (left_curl > 160 or right_curl > 160):
                curl_phase = "down"
            
            curl_feedback = feedback_system.check_curl(curl_phase)
            if curl_feedback:
                feedback_system.give_feedback(curl_feedback)

            current_time = time.time()
            if current_time - last_motivation_time > 15:  
                # Use a thread to speak motivation
                feedback_system.give_feedback(random.choice(motivation_phrases))
                last_motivation_time = current_time 

        # Draw landmarks and display info on frame
        mpDraw.draw_landmarks(img, results.pose_landmarks, mpPose.POSE_CONNECTIONS)
        cv2.putText(img, f"State: {state}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
        cv2.putText(img, f"Reps: {rep_count}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
        cv2.putText(img, f"Phase: {curl_phase}", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

    cv2.imshow("Workout Monitor", img)
    
    # Check if workout time is over
    if elapsed_time >= workout_duration:
        feedback_system.give_feedback("Workout complete!")
        break

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

#Speed factor(different for upwards and downwards)(Accordingly feedbacks will change)
#Music change
