# Vision prototype

Local video pose-landmark visualization using MediaPipe Pose Landmarker Full.

## Implemented

- Video upload through a Gradio interface.
- Detection of one person's body landmarks.
- Annotated video with landmarks and connections.
- Landmark colors based on visibility scores.
- JSON export containing frame timestamps, image landmarks,
  estimated world landmarks, visibility and presence scores.

This prototype does not assess squat technique or classify errors.

## Requirements

- Python 3.14 (used during local testing).
- Dependencies listed in requirements.txt.
- Pose Landmarker Full model at models/pose_landmarker_full.task.

## Setup

Run from the repository root:

    py -3.14 -m venv services/vision/.venv
    .\services\vision\.venv\Scripts\python.exe -m pip install -r services/vision/requirements.txt

Download the model in PowerShell:

    New-Item -ItemType Directory -Force services/vision/models
    Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task" -OutFile "services/vision/models/pose_landmarker_full.task"

## Run

From the repository root:

    .\services\vision\.venv\Scripts\python.exe services/vision/app.py

Open the local address printed in the terminal, upload a short video
and select "Detect body landmarks".

## Output

Each processing run creates a separate directory under outputs/:

- pose.mp4: annotated video.
- landmarks.json: landmark data and processing metadata.

Videos are converted to 30 FPS and a height of 720 pixels.
The output video has no audio.
JSON timestamps refer to the converted video.

The application processes videos locally and retains generated outputs
until they are manually removed.

## Observed limitations

During informal testing with squat videos:

- A frontal view produced more stable tracking than a three-quarter view.
- Partial body occlusion sometimes coincided with lower visibility
  and landmark jitter.
- Wrist and hand landmarks occasionally fluctuated.

These observations are not a formal accuracy evaluation.
Visibility scores do not guarantee coordinate accuracy.

No additional smoothing is applied by the application.

## Next research step

Evaluate squat repetition counting against manually labelled videos
before introducing technique classification or additional smoothing.