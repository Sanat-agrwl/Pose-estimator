# Real Time Pose-estimator and correction

Pose-estimator is a small proof-of-concept project that uses MediaPipe pose landmarks and OpenCV to measure body-joint angles and provide real-time spoken feedback for exercise form (bicep curls, air squats, etc.). The codebase contains simple scripts for extracting angle data from videos and running interactive workout monitors that count reps and give audio feedback.

**Key Features**
- Real-time pose landmark detection using MediaPipe.
- Angle calculation for joints (hip, knee, shoulder, elbow, wrist, ankle).
- Spoken feedback using `pyttsx3` and simple music playback with `pygame`.
- Offline data extraction from a reference video for analysis and plotting.

**Files**
- `POCTestingSquats.py`: Interactive air-squat monitor. Captures camera, computes angles, counts reps, gives verbal feedback and motivational prompts, and shows a simple UI with a timer and progress bar.
- `POCTestingSquatsInfoExtract.py`: Processes a reference video (`reference_capture` path) to extract many joint angles, draw angles on frames, build a pandas DataFrame and plot angle traces for analysis.
- `extract.py`: Angle-extraction demo focused on several key angles; computes and plots angle time series and contains logic notes for feedback thresholds.
- `testpoc.py`: Similar to the other POC scripts but targeted at bicep-curl detection and counting with spoken feedback and a progress UI.
- `report.pdf`: Project report (analysis, results, and notes). Open with a PDF viewer.

**Dependencies**
- Python 3.8+
- mediapipe
- opencv-python
- numpy
- pandas
- matplotlib
- seaborn
- scipy (optional, used in smoothing example)
- pyttsx3
- pygame

Install with pip (recommended in a virtualenv):

```bash
pip install mediapipe opencv-python numpy pandas matplotlib seaborn scipy pyttsx3 pygame
```

**Quick usage**
- To run the air-squat POC (camera):

```bash
python POCTestingSquats.py
```

- To extract angle data from a video, edit the path assigned to `reference_capture` inside `POCTestingSquatsInfoExtract.py` or `extract.py`, then run:

```bash
python POCTestingSquatsInfoExtract.py
# or
python extract.py
```

- To run the bicep-curl POC:

```bash
python testpoc.py
```

**Notes & Tips**
- The scripts assume a webcam (device 0) when running interactive POCs. If you want to use a video file, change the `cv2.VideoCapture(0)` to `cv2.VideoCapture('<path>')`.
- The angle calculations are done in 2D screen space from MediaPipe landmarks — results depend on camera placement and subject facing the camera.
- Several threshold values, cooldowns, and music file names are hard-coded for quick experimentation; tune them for your dataset or use-case.
- `pyttsx3` runs locally for speech; ensure your environment supports audio output.
