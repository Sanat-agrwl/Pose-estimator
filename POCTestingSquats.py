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
pose = mpPose.Pose(static_image_mode=False, model_complexity=1, smooth_landmarks=True, min_detection_confidence=0.5, min_tracking_confidence=0.5)
mpDraw = mp.solutions.drawing_utils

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

        # Load professional's data (replace with your actual data loading)
        # self.professional_data = self.load_professional_data()

        # Store previous angles and time for speed calculation
        # self.previous_left_curl = 0
        # self.previous_right_curl = 0
        # self.previous_time = time.time()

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
        

    def check_pose(self):
        left_hip_knee_ankle = self.get_average_angle("left_hip_knee_ankle")
        right_hip_knee_ankle = self.get_average_angle("right_hip_knee_ankle")
        knee_spread = self.get_average_angle("knee_spread")
        left_elbow_shoulder_hip = self.get_average_angle("left_elbow_shoulder_hip")
        right_elbow_shoulder_hip = self.get_average_angle("right_elbow_shoulder_hip")
        left_knee_ankle_toe = self.get_average_angle("left_knee_ankle_toe")
        right_knee_ankle_toe = self.get_average_angle("right_knee_ankle_toe")
        right_shoulder_hip_knee = self.get_average_angle("right_shoulder_hip_knee")
        left_shoulder_hip_knee = self.get_average_angle("left_shoulder_hip_knee")

        if left_elbow_shoulder_hip>20 or right_elbow_shoulder_hip>20:
            return "Keep your arms closer to your body"
        
        # if left_knee_ankle_toe <90 or right_knee_ankle_toe <90:
        #     return "Spread your foot apart"
        
        # if left_knee_ankle_toe >135 or right_knee_ankle_toe >135:
        #     return "Bring your foot little inward"
        
        if left_hip_knee_ankle < 160 or right_hip_knee_ankle < 160:
            return "Keep your legs straight"
        
        if right_shoulder_hip_knee<160 or left_shoulder_hip_knee<160:
            return "Keep your back straight"
        
        

        return "Ready to start"

    def check_squat(self, phase):
        #lets get right_knee_hip_hip angle and left_knee_hip_hip angle
        right_knee_hip_hip = self.get_average_angle("right_knee_hip_hip")
        left_knee_hip_hip = self.get_average_angle("left_knee_hip_hip")
        left_knee_ankle_toe = self.get_average_angle("left_knee_ankle_toe")
        right_knee_ankle_toe = self.get_average_angle("right_knee_ankle_toe")
        left_shoulder_hip_knee = self.get_average_angle("left_shoulder_hip_knee")
        right_shoulder_hip_knee = self.get_average_angle("right_shoulder_hip_knee")
        f1 = None
        f2 = None
        f3 = None
        f4 = None

        # if phase == "up" and (left_knee_hip_hip > 90 or right_knee_hip_hip > 90):
        #     f1 = "Dont spread your legs too much"
        # elif phase == "up" and (left_knee_hip_hip <70 or right_knee_hip_hip < 70):
        #     f1 = "Spread your legs a little more"
        
        # if left_knee_ankle_toe <90 or right_knee_ankle_toe <90:
        #     f2 = "Tilt your foot outward"
        
        # if left_knee_ankle_toe >135 or right_knee_ankle_toe >135:
        #     f2 = "Bring your foot little inward"
        
        if phase == "down":
            # if left_knee_ankle_toe < 85 or right_knee_ankle_toe < 60:
            #     f3 = "Dont tilt your knee outward too much"
            # elif left_knee_ankle_toe > 110 or right_knee_ankle_toe > 90:
            #     f3 = "Dont tilt your knee inward too much"

            if left_shoulder_hip_knee < 90 or right_shoulder_hip_knee < 90:
                f4 = "Dont take your glutes too down"
            elif left_shoulder_hip_knee > 120 or right_shoulder_hip_knee > 120:
                f4 = "Bring your glutes a little down next time"

            
        # # Find the closest matching angle from the professional's data
        # closest_match = None
        # min_angle_diff = float('inf')
        # for data_point in self.professional_data:
        #     angle_diff = abs(left_curl - data_point["left_curl"]) + abs(right_curl - data_point["right_curl"])
        #     if angle_diff < min_angle_diff:
        #         min_angle_diff = angle_diff
        #         closest_match = data_point

        # if closest_match:
        #     # Get professional's speed at the matching angle
        #     professional_left_curl_speed = closest_match["left_curl_speed"]
        #     professional_right_curl_speed = closest_match["right_curl_speed"]

        #     # Calculate speed difference 
        #     current_time = time.time()
        #     speed_difference = abs(left_curl - self.previous_left_curl) / (current_time - self.previous_time) + abs(right_curl - self.previous_right_curl) / (current_time - self.previous_time)
        #     self.previous_left_curl = left_curl
        #     self.previous_right_curl = right_curl
        #     self.previous_time = current_time

        #     # Give feedback based on speed difference
        #     if speed_difference > 30:  # Example: If speed is too fast
        #         f2 =  "Slow down your curls"
        #     elif speed_difference < 30:  # Example: If speed is too slow
        #         f2 =  "Come on, a little faster"
            
        #apeend all feedbacks if not none
        feedbacks = [f1, f2, f3, f4]
        feedbacks = [f for f in feedbacks if f is not None]
        return " ".join(feedbacks) if feedbacks else None
        

    # def load_professional_data(self):
    #     # Example: Load professional data from a file
    #     # ... (replace with your actual data loading)
    #     professional_data = []
    #     with open("professional_data.csv", "r") as f:
    #         # Assuming the CSV has columns like "frame_no", "left_curl", "right_curl", "left_curl_speed", "right_curl_speed"
    #         next(f)
    #         for line in f:
    #             frame_no, left_curl, right_curl, left_curl_speed, right_curl_speed = map(float, line.strip().split(","))
    #             professional_data.append({
    #                 "frame_no": frame_no,
    #                 "left_curl": left_curl,
    #                 "right_curl": right_curl,
    #                 "left_curl_speed": left_curl_speed,
    #                 "right_curl_speed": right_curl_speed
    #             })
    #     return professional_data
    

feedback_system = FeedbackSystem()
pygame.mixer.init()

def play_workout_music(music_file):
    """Plays workout music in the background."""
    pygame.mixer.music.set_volume(0.4)
    pygame.mixer.music.load(music_file)
    pygame.mixer.music.play(-1)  # -1 plays the music on a loop

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)  # Reduced resolution
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    print("Error: Could not open camera.")
    exit()
ret, first_frame = cap.read()
if not ret:
    print("Error: Could not read from camera.")
    exit()

progress_bar_color = (0, 255, 0)  # Green
progress_bar_thickness = 10
progress_bar_height = 20
max_reps = 15

# Workout duration (in seconds)
workout_duration = 60  # 1 minute

def start_stream_with_timer(seconds):
  start_time = time.time()
  while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
      break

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
squat_phase = "up"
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
    results = pose.process(img_rgb)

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

        left_elbow = [landmarks[mpPose.PoseLandmark.LEFT_ELBOW.value].x, landmarks[mpPose.PoseLandmark.LEFT_ELBOW.value].y]
        right_elbow = [landmarks[mpPose.PoseLandmark.RIGHT_ELBOW.value].x, landmarks[mpPose.PoseLandmark.RIGHT_ELBOW.value].y]
        feedback_system.update_angle("left_shoulder_elbow_wrist", calculate_angle(left_shoulder, left_elbow, left_wrist))
        feedback_system.update_angle("right_shoulder_elbow_wrist", calculate_angle(right_shoulder, right_elbow, right_wrist))

        left_knee = [landmarks[mpPose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mpPose.PoseLandmark.LEFT_KNEE.value].y]
        left_ankle = [landmarks[mpPose.PoseLandmark.LEFT_ANKLE.value].x, landmarks[mpPose.PoseLandmark.LEFT_ANKLE.value].y]
        left_toe = [landmarks[mpPose.PoseLandmark.LEFT_FOOT_INDEX.value].x, landmarks[mpPose.PoseLandmark.LEFT_FOOT_INDEX.value].y]
        feedback_system.update_angle("left_knee_ankle_toe", calculate_angle(left_knee, left_ankle, left_toe))

        right_knee = [landmarks[mpPose.PoseLandmark.RIGHT_KNEE.value].x, landmarks[mpPose.PoseLandmark.RIGHT_KNEE.value].y]
        right_ankle = [landmarks[mpPose.PoseLandmark.RIGHT_ANKLE.value].x, landmarks[mpPose.PoseLandmark.RIGHT_ANKLE.value].y]
        right_toe = [landmarks[mpPose.PoseLandmark.RIGHT_FOOT_INDEX.value].x, landmarks[mpPose.PoseLandmark.RIGHT_FOOT_INDEX.value].y]
        feedback_system.update_angle("right_knee_ankle_toe", calculate_angle(right_knee, right_ankle, right_toe))

        right_shoulder = [landmarks[mpPose.PoseLandmark.RIGHT_SHOULDER.value].x, landmarks[mpPose.PoseLandmark.RIGHT_SHOULDER.value].y]
        right_hip = [landmarks[mpPose.PoseLandmark.RIGHT_HIP.value].x, landmarks[mpPose.PoseLandmark.RIGHT_HIP.value].y]
        right_knee = [landmarks[mpPose.PoseLandmark.RIGHT_KNEE.value].x, landmarks[mpPose.PoseLandmark.RIGHT_KNEE.value].y]
        feedback_system.update_angle("right_shoulder_hip_knee", calculate_angle(right_shoulder, right_hip, right_knee))

        left_shoulder = [landmarks[mpPose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mpPose.PoseLandmark.LEFT_SHOULDER.value].y]
        left_hip = [landmarks[mpPose.PoseLandmark.LEFT_HIP.value].x, landmarks[mpPose.PoseLandmark.LEFT_HIP.value].y]
        left_knee = [landmarks[mpPose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mpPose.PoseLandmark.LEFT_KNEE.value].y]
        feedback_system.update_angle("left_shoulder_hip_knee", calculate_angle(left_shoulder, left_hip, left_knee))

        #Lets get right_knee_hip_hip angle
        right_knee = [landmarks[mpPose.PoseLandmark.RIGHT_KNEE.value].x, landmarks[mpPose.PoseLandmark.RIGHT_KNEE.value].y]
        right_hip = [landmarks[mpPose.PoseLandmark.RIGHT_HIP.value].x, landmarks[mpPose.PoseLandmark.RIGHT_HIP.value].y]
        left_hip = [landmarks[mpPose.PoseLandmark.LEFT_HIP.value].x, landmarks[mpPose.PoseLandmark.LEFT_HIP.value].y]
        feedback_system.update_angle("right_knee_hip_hip", calculate_angle(right_knee, right_hip, left_hip))

        #Lets get left_knee_hip_hip angle
        left_knee = [landmarks[mpPose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mpPose.PoseLandmark.LEFT_KNEE.value].y]
        left_hip = [landmarks[mpPose.PoseLandmark.LEFT_HIP.value].x, landmarks[mpPose.PoseLandmark.LEFT_HIP.value].y]
        right_hip = [landmarks[mpPose.PoseLandmark.RIGHT_HIP.value].x, landmarks[mpPose.PoseLandmark.RIGHT_HIP.value].y]
        feedback_system.update_angle("left_knee_hip_hip", calculate_angle(left_knee, left_hip, right_hip))

        # Timer
        elapsed_time = time.time() - start_time
        timer_text = f"Time: {int(elapsed_time // 60):02d}:{int(elapsed_time % 60):02d}"
        cv2.putText(img, timer_text, (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
        
        # Progress Bar 
        progress_bar_x = 600  # x-coordinate for the bar (adjust as needed)
        progress_bar_y = 150  # y-coordinate for the bar (adjust as needed)
        progress_bar_width = progress_bar_thickness
        progress_bar_height = int((rep_count / max_reps) * 300)  # Adjust height based on reps
        cv2.rectangle(img, (progress_bar_x, progress_bar_y), (progress_bar_x + progress_bar_width, progress_bar_y + progress_bar_height), progress_bar_color, progress_bar_thickness)
        
        # if state == "setup":
        #     angle_right = feedback_system.get_right_elbow_shoulder_hip_angle()
        #     cv2.putText(img, f"Right Elbow-Shoulder-Hip Angle: {angle_right:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            
        #     angle_left = feedback_system.get_left_elbow_shoulder_hip_angle()
        #     cv2.putText(img, f"Left Elbow-Shoulder-Hip Angle: {angle_left:.2f}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2) 
        #     # Draw the angle on the image
            
        if state == "setup":
            pose_feedback = feedback_system.check_pose()
            feedback_system.give_feedback(pose_feedback)
            if pose_feedback == "Ready to start":
                state = "exercise"
                feedback_system.give_feedback("Begin your air squats")
                last_motivation_time = time.time()
        
        elif state == "exercise":
            
            left_hip = left_hip_knee_ankle = feedback_system.get_average_angle("left_hip_knee_ankle")
            right_hip = right_hip_knee_ankle = feedback_system.get_average_angle("right_hip_knee_ankle")

            
            if squat_phase == "up" and (left_hip <= 105):
                squat_phase = "down"
                rep_count += 1
                feedback_system.give_feedback(f"Rep {rep_count}")
            elif squat_phase == "down" and (left_hip >= 165):
                squat_phase = "up"
            
            squat_feedback = feedback_system.check_squat(squat_phase)
            current_time = time.time()
            if current_time - last_motivation_time > 15:  
                squat_feedback = squat_feedback + " " + random.choice(motivation_phrases)
                feedback_system.give_feedback(squat_feedback)
            else:
                squat_feedback = squat_feedback
                if squat_feedback:
                    feedback_system.give_feedback(squat_feedback)

            
            if current_time - last_motivation_time > 15:  
                # Use a thread to speak motivation
                feedback_system.give_feedback(random.choice(motivation_phrases))
                last_motivation_time = current_time 

        # Draw landmarks and display info on frame
        mpDraw.draw_landmarks(img, results.pose_landmarks, mpPose.POSE_CONNECTIONS)
        cv2.putText(img, f"State: {state}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
        cv2.putText(img, f"Reps: {rep_count}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
        cv2.putText(img, f"Phase: {squat_phase}", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
    
    cTime = time.time()
    fps = 1/(cTime - pTime)
    pTime = cTime
    cv2.putText(img, str(int(fps)), (70,50), cv2.FONT_HERSHEY_PLAIN, 3, (255,0,0), 3)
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
#Think about how back posture can be tracked better

#Improvements:
    #Extra reps when one hand move removed
    #Progress bar soughted
    #model_complexity paramter of mediapipe increased from 1 to 2, now more smooth pose landmarking and less sensitive to noise
    #The problem of motivation phrases not being said after 15 seconds is solved 
    #Speed related feedback added(To be refined)