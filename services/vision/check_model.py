from pathlib import Path

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

MODEL_PATH = (
    Path(__file__).resolve().parent
    / "models"
    / "pose_landmarker_full.task"
)

options = vision.PoseLandmarkerOptions(
    base_options=python.BaseOptions(
        model_asset_path=str(MODEL_PATH),
    ),
    running_mode=vision.RunningMode.VIDEO,
    num_poses=1,
)

with vision.PoseLandmarker.create_from_options(options):
    print("Pose Landmarker Full loaded successfully")