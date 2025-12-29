import cv2
import mediapipe as mp
import time
import math
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.signal import savgol_filter
import os
import pyttsx3
engine = pyttsx3.init()

mpPose = mp.solutions.pose
pose = mpPose.Pose(static_image_mode=False, model_complexity=2, smooth_landmarks=True, min_detection_confidence=0.5, min_tracking_confidence=0.5)
mpDraw = mp.solutions.drawing_utils

reference_capture = cv2.VideoCapture('/Users/sanat/Desktop/ssquat.mp4')

pTime = 0
i=0 #frame number
# #Lets get the relevant angles for bicep curls
relevant_angles = {"LEFT_SHOULDER_ELBOW_WRIST_angle": [],"RIGHT_SHOULDER_ELBOW_WRIST_angle": [],"left_elbow_shoulder_hip": [],"right_elbow_shoulder_hip": [], "right_knee_hip_hip":[],"left_knee_hip_hip": [],"right_hip_knee_ankle": [],"left_hip_knee_ankle": [],"right_shoulder_hip_knee":[],"left_shoulder_hip_knee":[],"right_knee_ankle_toe":[],"left_knee_ankle_toe":[]}

# #Limitations:
# #1 The person should be in the front of camera, not sideways since we are calc angles in 2D space.
# #2 Ignoring back posture(back tilt) for bicep curl for now.

while True:
    
    success, img = reference_capture.read() #Reads the image from the camera
    if not success:
        break

   
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB) #Converts the image from BGR to RGB since mediapipe uses RGB images
    results = pose.process(imgRGB) 
#     # print(results.pose_landmarks)
    if results.pose_landmarks: 
        mpDraw.draw_landmarks(img, results.pose_landmarks, mpPose.POSE_CONNECTIONS) #Draws the landmarks on the image
        for id, lm in enumerate(results.pose_landmarks.landmark): #iterates over the 33 landmarks of this img.
            if id <29 and id not in range(1,11) and id not in range(17,23):
                h, w, c = img.shape 
                # print(i, id, lm) #right now x,y and z are normalized values. Lets convert them to pixels below.
                cx, cy = int(lm.x*w), int(lm.y*h) #Normalized coordinates -> Pixel Coordinates
                cv2.circle(img, (cx,cy), 5, (255,0,0), cv2.FILLED) #Draws a circle at the pixel coordinates
        
        landmarks= results.pose_landmarks.landmark

#         # We try to extract ear-shoulder-hip angle
        left_elbow = [landmarks[mpPose.PoseLandmark.LEFT_ELBOW.value].x, landmarks[mpPose.PoseLandmark.LEFT_ELBOW.value].y]
        right_elbow = [landmarks[mpPose.PoseLandmark.RIGHT_ELBOW.value].x, landmarks[mpPose.PoseLandmark.RIGHT_ELBOW.value].y]
        left_wrist = [landmarks[mpPose.PoseLandmark.LEFT_WRIST.value].x, landmarks[mpPose.PoseLandmark.LEFT_WRIST.value].y]
        right_wrist = [landmarks[mpPose.PoseLandmark.RIGHT_WRIST.value].x, landmarks[mpPose.PoseLandmark.RIGHT_WRIST.value].y]
        left_knee = [landmarks[mpPose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mpPose.PoseLandmark.LEFT_KNEE.value].y]
        right_knee = [landmarks[mpPose.PoseLandmark.RIGHT_KNEE.value].x, landmarks[mpPose.PoseLandmark.RIGHT_KNEE.value].y]
        left_ankle = [landmarks[mpPose.PoseLandmark.LEFT_ANKLE.value].x, landmarks[mpPose.PoseLandmark.LEFT_ANKLE.value].y]
        right_ankle = [landmarks[mpPose.PoseLandmark.RIGHT_ANKLE.value].x, landmarks[mpPose.PoseLandmark.RIGHT_ANKLE.value].y]
        left_hip = [landmarks[mpPose.PoseLandmark.LEFT_HIP.value].x, landmarks[mpPose.PoseLandmark.LEFT_HIP.value].y]
        right_hip= [landmarks[mpPose.PoseLandmark.RIGHT_HIP.value].x, landmarks[mpPose.PoseLandmark.RIGHT_HIP.value].y]
        left_shoulder = [landmarks[mpPose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mpPose.PoseLandmark.LEFT_SHOULDER.value].y]
        right_shoulder = [landmarks[mpPose.PoseLandmark.RIGHT_SHOULDER.value].x, landmarks[mpPose.PoseLandmark.RIGHT_SHOULDER.value].y]
        left_foot = [landmarks[mpPose.PoseLandmark.LEFT_FOOT_INDEX.value].x, landmarks[mpPose.PoseLandmark.LEFT_FOOT_INDEX.value].y]
        right_foot = [landmarks[mpPose.PoseLandmark.RIGHT_FOOT_INDEX.value].x, landmarks[mpPose.PoseLandmark.RIGHT_FOOT_INDEX.value].y]

        
        leftelbow_leftshoulder_vector = [left_elbow[0] - left_shoulder[0], left_elbow[1] - left_shoulder[1]]
        leftshoulder_lefthip_vector = [left_shoulder[0] - left_hip[0], left_shoulder[1] - left_hip[1]]
        cos1_angle = (leftelbow_leftshoulder_vector[0]*leftshoulder_lefthip_vector[0] + leftelbow_leftshoulder_vector[1]*leftshoulder_lefthip_vector[1]) / (math.sqrt(leftelbow_leftshoulder_vector[0]**2 + leftelbow_leftshoulder_vector[1]**2) * math.sqrt(leftshoulder_lefthip_vector[0]**2 + leftshoulder_lefthip_vector[1]**2))    
        relevant_angles["left_elbow_shoulder_hip"].append(math.degrees(math.acos(cos1_angle))) #Angle in Degrees
        

        
        rightelbow_rightshoulder_vector = [right_elbow[0] - right_shoulder[0], right_elbow[1] - right_shoulder[1]]
        rightshoulder_righthip_vector = [right_shoulder[0] - right_hip[0], right_shoulder[1] - right_hip[1]]
        cos2_angle = (rightelbow_rightshoulder_vector[0]*rightshoulder_righthip_vector[0] + rightelbow_rightshoulder_vector[1]*rightshoulder_righthip_vector[1]) / (math.sqrt(rightelbow_rightshoulder_vector[0]**2 + rightelbow_rightshoulder_vector[1]**2) * math.sqrt(rightshoulder_righthip_vector[0]**2 + rightshoulder_righthip_vector[1]**2))
        relevant_angles["right_elbow_shoulder_hip"].append(math.degrees(math.acos(cos2_angle))) #Angle in Degrees
        
        

        left_wrist = [landmarks[mpPose.PoseLandmark.LEFT_WRIST.value].x, landmarks[mpPose.PoseLandmark.LEFT_WRIST.value].y]
        leftwrist_leftelbow_vector = [left_wrist[0] - left_elbow[0], left_wrist[1] - left_elbow[1]]
        cos3_angle = (leftelbow_leftshoulder_vector[0]*leftwrist_leftelbow_vector[0] + leftelbow_leftshoulder_vector[1]*leftwrist_leftelbow_vector[1]) / (math.sqrt(leftelbow_leftshoulder_vector[0]**2 + leftelbow_leftshoulder_vector[1]**2) * math.sqrt(leftwrist_leftelbow_vector[0]**2 + leftwrist_leftelbow_vector[1]**2))
        relevant_angles["LEFT_SHOULDER_ELBOW_WRIST_angle"].append(math.degrees(math.acos(cos3_angle))) #Angle in Degrees
        
        

        right_wrist = [landmarks[mpPose.PoseLandmark.RIGHT_WRIST.value].x, landmarks[mpPose.PoseLandmark.RIGHT_WRIST.value].y]
        rightwrist_rightelbow_vector = [right_wrist[0] - right_elbow[0], right_wrist[1] - right_elbow[1]]
        cos4_angle= (rightelbow_rightshoulder_vector[0]*rightwrist_rightelbow_vector[0] + rightelbow_rightshoulder_vector[1]*rightwrist_rightelbow_vector[1]) / (math.sqrt(rightelbow_rightshoulder_vector[0]**2 + rightelbow_rightshoulder_vector[1]**2) * math.sqrt(rightwrist_rightelbow_vector[0]**2 + rightwrist_rightelbow_vector[1]**2))
        relevant_angles["RIGHT_SHOULDER_ELBOW_WRIST_angle"].append(math.degrees(math.acos(cos4_angle))) #Angle in Degrees
        
        h, w, c = img.shape
        right_elbow_px = (int(right_elbow[0] * w), int(right_elbow[1] * h))
        right_shoulder_px = (int(right_shoulder[0] * w), int(right_shoulder[1] * h))
        right_wrist_px = (int(right_wrist[0] * w), int(right_wrist[1] * h))

        
        cv2.line(img, right_wrist_px, right_elbow_px, (255, 255, 0), 3)
        cv2.line(img, right_elbow_px, right_shoulder_px, (255, 255, 0), 3)
        cv2.circle(img, right_elbow_px, 5, (0, 0, 255), cv2.FILLED)
        cv2.putText(img, f"{math.degrees(math.acos(cos4_angle)):.2f}", right_elbow_px, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            
        left_elbow_px = (int(left_elbow[0] * w), int(left_elbow[1] * h))
        left_shoulder_px = (int(left_shoulder[0] * w), int(left_shoulder[1] * h))
        left_wrist_px = (int(left_wrist[0] * w), int(left_wrist[1] * h))

        
        cv2.line(img, left_wrist_px, left_elbow_px, (255, 255, 0), 3)
        cv2.line(img, left_elbow_px, right_shoulder_px, (255, 255, 0), 3)
        cv2.circle(img, left_elbow_px, 5, (0, 0, 255), cv2.FILLED)
        cv2.putText(img, f"{math.degrees(math.acos(cos3_angle)):.2f}", left_elbow_px, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)

        right_knee_right_hip_vector = [right_knee[0] - right_hip[0], right_knee[1] - right_hip[1]]
        right_hip_left_hip_vector = [right_hip[0] - left_hip[0], right_hip[1] - left_hip[1]]
        cos9_angle = (right_knee_right_hip_vector[0]*right_hip_left_hip_vector[0] + right_knee_right_hip_vector[1]*right_hip_left_hip_vector[1]) / (math.sqrt(right_knee_right_hip_vector[0]**2 + right_knee_right_hip_vector[1]**2) * math.sqrt(right_hip_left_hip_vector[0]**2 + right_hip_left_hip_vector[1]**2))
        relevant_angles["right_knee_hip_hip"].append(math.degrees(math.acos(cos9_angle)))


        left_knee_left_hip_vector = [left_knee[0] - left_hip[0], left_knee[1] - left_hip[1]]
        left_knee_left_ankle_vector = [left_knee[0] - left_ankle[0], left_knee[1] - left_ankle[1]]
        cos7_angle = (left_knee_left_hip_vector[0]*left_knee_left_ankle_vector[0] + left_knee_left_hip_vector[1]*left_knee_left_ankle_vector[1]) / (math.sqrt(left_knee_left_hip_vector[0]**2 + left_knee_left_hip_vector[1]**2) * math.sqrt(left_knee_left_ankle_vector[0]**2 + left_knee_left_ankle_vector[1]**2))
        relevant_angles["left_hip_knee_ankle"].append(math.degrees(math.acos(cos7_angle))) #Angle in Degrees
        
        

        right_knee_right_hip_vector = [right_knee[0] - right_hip[0], right_knee[1] - right_hip[1]]
        right_knee_right_ankle_vector = [right_knee[0] - right_ankle[0], right_knee[1] - right_ankle[1]]
        cos8_angle = (right_knee_right_hip_vector[0]*right_knee_right_ankle_vector[0] + right_knee_right_hip_vector[1]*right_knee_right_ankle_vector[1]) / (math.sqrt(right_knee_right_hip_vector[0]**2 + right_knee_right_hip_vector[1]**2) * math.sqrt(right_knee_right_ankle_vector[0]**2 + right_knee_right_ankle_vector[1]**2))
        relevant_angles["right_hip_knee_ankle"].append(math.degrees(math.acos(cos8_angle)))
        
    
           
        # Draw the angle on the image
        h, w, c = img.shape
        right_knee_px = (int(right_knee[0] * w), int(right_knee[1] * h))
        right_ankle_px = (int(right_ankle[0] * w), int(right_ankle[1] * h))
        right_hip_px = (int(right_hip[0] * w), int(right_hip[1] * h))

        
        cv2.line(img, right_ankle_px, right_knee_px, (255, 255, 0), 3)
        cv2.line(img, right_knee_px, right_hip_px, (255, 255, 0), 3)
        cv2.circle(img, right_knee_px, 5, (0, 0, 255), cv2.FILLED)
        cv2.putText(img, f"{math.degrees(math.acos(cos8_angle)):.2f}", right_knee_px, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
        

        #Lets calc left_knee_hip_hip angle
        left_knee_left_hip_vector = [left_knee[0] - left_hip[0], left_knee[1] - left_hip[1]]
        left_hip_right_hip_vector = [left_hip[0] - right_hip[0], left_hip[1] - right_hip[1]]
        cos10_angle = (left_knee_left_hip_vector[0]*left_hip_right_hip_vector[0] + left_knee_left_hip_vector[1]*left_hip_right_hip_vector[1]) / (math.sqrt(left_knee_left_hip_vector[0]**2 + left_knee_left_hip_vector[1]**2) * math.sqrt(left_hip_right_hip_vector[0]**2 + left_hip_right_hip_vector[1]**2))
        relevant_angles["left_knee_hip_hip"].append(math.degrees(math.acos(cos10_angle)))

        #Lets calc right_shoulder_hip_knee angle
        right_shoulder_right_hip_vector = [right_shoulder[0] - right_hip[0], right_shoulder[1] - right_hip[1]]
        right_hip_right_knee_vector = [right_knee[0] - right_hip[0], right_knee[1] - right_hip[1]]
        cos11_angle = (right_shoulder_right_hip_vector[0]*right_hip_right_knee_vector[0] + right_shoulder_right_hip_vector[1]*right_hip_right_knee_vector[1]) / (math.sqrt(right_shoulder_right_hip_vector[0]**2 + right_shoulder_right_hip_vector[1]**2) * math.sqrt(right_hip_right_knee_vector[0]**2 + right_hip_right_knee_vector[1]**2))
        relevant_angles["right_shoulder_hip_knee"].append(math.degrees(math.acos(cos11_angle)))

        #Lets calc left_shoulder_hip_knee angle
        left_shoulder_left_hip_vector = [left_shoulder[0] - left_hip[0], left_shoulder[1] - left_hip[1]]
        left_hip_left_knee_vector = [left_knee[0] - left_hip[0], left_knee[1] - left_hip[1]]
        cos12_angle = (left_shoulder_left_hip_vector[0]*left_hip_left_knee_vector[0] + left_shoulder_left_hip_vector[1]*left_hip_left_knee_vector[1]) / (math.sqrt(left_shoulder_left_hip_vector[0]**2 + left_shoulder_left_hip_vector[1]**2) * math.sqrt(left_hip_left_knee_vector[0]**2 + left_hip_left_knee_vector[1]**2))
        relevant_angles["left_shoulder_hip_knee"].append(math.degrees(math.acos(cos12_angle)))       

        #Lets calc right_knee_ankle_toe angle.
        right_knee_right_ankle_vector = [right_knee[0] - right_ankle[0], right_knee[1] - right_ankle[1]]
        right_ankle_right_foot_vector = [right_foot[0] - right_ankle[0], right_foot[1] - right_ankle[1]]
        cos13_angle = (right_knee_right_ankle_vector[0]*right_ankle_right_foot_vector[0] + right_knee_right_ankle_vector[1]*right_ankle_right_foot_vector[1]) / (math.sqrt(right_knee_right_ankle_vector[0]**2 + right_knee_right_ankle_vector[1]**2) * math.sqrt(right_ankle_right_foot_vector[0]**2 + right_ankle_right_foot_vector[1]**2))
        relevant_angles["right_knee_ankle_toe"].append(math.degrees(math.acos(cos13_angle)))

        #Lets calc left_knee_ankle_toe angle.
        left_knee_left_ankle_vector = [left_knee[0] - left_ankle[0], left_knee[1] - left_ankle[1]]
        left_ankle_left_foot_vector = [left_foot[0] - left_ankle[0], left_foot[1] - left_ankle[1]]
        cos14_angle = (left_knee_left_ankle_vector[0]*left_ankle_left_foot_vector[0] + left_knee_left_ankle_vector[1]*left_ankle_left_foot_vector[1]) / (math.sqrt(left_knee_left_ankle_vector[0]**2 + left_knee_left_ankle_vector[1]**2) * math.sqrt(left_ankle_left_foot_vector[0]**2 + left_ankle_left_foot_vector[1]**2))
        relevant_angles["left_knee_ankle_toe"].append(math.degrees(math.acos(cos14_angle)))



# # The video I am providing is a video of a person doing pushups and is a professional. 
    i +=1
    cTime = time.time()
    fps = 1/(cTime - pTime)
    pTime = cTime

    cv2.putText(img, str(int(fps)), (70,50), cv2.FONT_HERSHEY_PLAIN, 3, (255,0,0), 3)

    # cv2.imshow("Image", img)
    cv2.imshow('air squats', img)

    if cv2.waitKey(1) == ord('q'):
        break

reference_capture.release()
cv2.destroyAllWindows()

# # lets convert the relevant angles to a dataframe
df = pd.DataFrame(relevant_angles)
print(df)

# #lets subtract the left_elbow_shoulder_hip angle and right_elbow_shoulder_hip angle from 180 to get the correct angle
df["left_elbow_shoulder_hip"] = 180 - df["left_elbow_shoulder_hip"]
df["right_elbow_shoulder_hip"] = 180 - df["right_elbow_shoulder_hip"]

df["LEFT_SHOULDER_ELBOW_WRIST_angle"] = 180 - df["LEFT_SHOULDER_ELBOW_WRIST_angle"]
df["RIGHT_SHOULDER_ELBOW_WRIST_angle"] = 180 - df["RIGHT_SHOULDER_ELBOW_WRIST_angle"]
# #lets plot the angles vs time(frame number). All angles(columns) separately

for col in df.columns:
    plt.plot(df[col])
    plt.title(col)
    plt.xlabel("Frame Number")
    plt.ylabel("Angle")
    plt.show()



# left_curl_angles = df["LEFT_SHOULDER_ELBOW_WRIST_angle"]
# right_curl_angles = df["RIGHT_SHOULDER_ELBOW_WRIST_angle"]
# smoothed_left_curl = savgol_filter(left_curl_angles, 10, 3)
# smmoothed_right_curl = savgol_filter(right_curl_angles, 10, 3)
# fps = 23
# time_intervals = [i/fps for i in range(len(left_curl_angles))]

# left_curl_speeds = np.diff(smoothed_left_curl)/np.diff(time_intervals)
# right_curl_speeds = np.diff(smmoothed_right_curl)/np.diff(time_intervals)
# left_curl_speeds  = np.insert(left_curl_speeds, 0, 0)
# right_curl_speeds = np.insert(right_curl_speeds, 0, 0)

# data = {
#     "frame_no": [i for i in range(len(left_curl_angles))],
#     "left_curl" : left_curl_angles,
#     "right_curl": right_curl_angles,
#     "left_curl_speed" : left_curl_speeds,
#     "right_curl_speed": right_curl_speeds
# }
# #Lets plot the speeds
# plt.plot(time_intervals, left_curl_speeds, label="Left Curl Speed")
# plt.plot(time_intervals, right_curl_speeds, label="Right Curl Speed")
# plt.xlabel("Time (s)")
# plt.ylabel("Speed")
# plt.legend()
# plt.show()

# #Lets plot the speed vs angle
# plt.plot(left_curl_angles, left_curl_speeds, label="Left Curl Speed")
# # plt.plot(right_curl_angles, right_curl_speeds, label="Right Curl Speed")
# plt.xlabel("Angle")
# plt.ylabel("Speed")
# plt.legend()
# plt.show()

# There are actually quite a lot of variation between left and right at many common angles

#lets keep the dtypes as float for all columns
# df = pd.DataFrame(data, dtype=float)
# df.dtypes
# df.to_csv("professional_data.csv", index=False)
#Lets now provide feedback basis on realtime feed.
#First lets write the logic for feedback.

#For left_hip_knee_ankle: 
#If angle is less than 177-5%, then feedback = "Dont bend your left knee too much"
#If angle is more than 179+5%, then feedback = "Bend your left knee a little more"

#For right_hip_knee_ankle: 
#If angle is less than 177-5%, then feedback = "Dont bend your right knee too much"
#If angle is more than 179+5%, then feedback = "Bend your right knee a little more"

#For right_knee_hip_hip+left_knee_hip_hip:
#If angle is less than correct-5%, then feedback = "Spread your legs a bit more. Oh yeah!"
#If angle is more than correct+5%, then feedback = "Dont spread your legs too much. Thats what she didnt say."

#For left_elbow_shoulder_hip:
#If angle is less than 4.5-5%, then feedback = "Take your left hand slightly away from your body"
#If angle is more than 8.5+5%, then feedback = "Take your left hand slightly closer to your body"

#For right_elbow_shoulder_hip:
#If angle is less than 4.8-5%, then feedback = "Take your right hand slightly away from your body"
#If angle is more than 10+5%, then feedback = "Take your right hand slightly closer to your body"

#For LEFT_SHOULDER_ELBOW_WRIST:
#While taking the dumbell upwards, if highest angle is less than 0.5-5%, then feedback = "Remember to curl your left hand slightly more upwards next time"
#While taking the dumbell upwards, if highest angle is more than 0+5%, then feedback = "Remember to curl your left hand slightly less upwards next time"
#While taking the dumbell downwards, if lowest angle is less than 160-5%, then feedback = "Remember to curl your left hand slightly more downwards next time"
#While taking the dumbell downwards, if lowest angle is more than 175+5%, then feedback = "Remember to curl your left hand slightly less downwards next time"

#For RIGHT_SHOULDER_ELBOW_WRIST:
#While taking the dumbell upwards, if highest angle is less than 0.5-5%, then feedback = "Remember to curl your right hand slightly more upwards next time"
#While taking the dumbell upwards, if highest angle is more than 0+5%, then feedback = "Remember to curl your right hand slightly less upwards next time"
#While taking the dumbell downwards, if lowest angle is less than 160-5%, then feedback = "Remember to curl your right hand slightly more downwards next time"
#While taking the dumbell downwards, if lowest angle is more than 175+5%, then feedback = "Remember to curl your right hand slightly less downwards next time"


