import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import cv2
import imageio_ffmpeg
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "pose_landmarker_full.task"
OUTPUT_DIR = BASE_DIR / "outputs"

FPS = 30
VISIBILITY_THRESHOLD = 0.5

CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 7),
    (0, 4), (4, 5), (5, 6), (6, 8), (9, 10),
    (11, 12), (11, 13), (13, 15),
    (15, 17), (15, 19), (15, 21), (17, 19),
    (12, 14), (14, 16), (16, 18),
    (16, 20), (16, 22), (18, 20),
    (11, 23), (12, 24), (23, 24),
    (23, 25), (24, 26), (25, 27), (26, 28),
    (27, 29), (28, 30), (29, 31), (30, 32),
    (27, 31), (28, 32),
]


def run_ffmpeg(arguments):
    result = subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-hide_banner",
            "-loglevel", "error",
            "-nostdin",
            "-y",
            *arguments,
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg failed:\n{result.stderr[-3000:]}")


def serialize_landmarks(landmarks):
    return [
        {
            "index": index,
            "x": point.x,
            "y": point.y,
            "z": point.z,
            "visibility": point.visibility,
            "presence": point.presence,
        }
        for index, point in enumerate(landmarks)
    ]


def draw_pose(frame, landmarks):
    height, width = frame.shape[:2]
    points = {}
    visibility = {}
    low_visibility_count = 0

    for index, point in enumerate(landmarks):
        score = point.visibility or 0.0
        visibility[index] = score

        if score < VISIBILITY_THRESHOLD:
            low_visibility_count += 1

        if 0 <= point.x <= 1 and 0 <= point.y <= 1:
            points[index] = (
                round(point.x * (width - 1)),
                round(point.y * (height - 1)),
            )

    for start, end in CONNECTIONS:
        if start not in points or end not in points:
            continue

        weakest_score = min(visibility[start], visibility[end])

        if weakest_score < VISIBILITY_THRESHOLD:
            continue

        color = (
            (0, 220, 0)
            if weakest_score >= 0.8
            else (0, 200, 255)
        )

        cv2.line(
            frame,
            points[start],
            points[end],
            color,
            2,
            cv2.LINE_AA,
        )

    for index, position in points.items():
        score = visibility[index]

        if score >= 0.8:
            color = (0, 220, 0)
        elif score >= VISIBILITY_THRESHOLD:
            color = (0, 200, 255)
        else:
            color = (150, 150, 150)

        cv2.circle(frame, position, 4, color, -1)

    label = (
        f"Low visibility: {low_visibility_count}/{len(landmarks)}"
    )

    # Чёрная обводка делает текст читаемым на светлом фоне.
    cv2.putText(
        frame, label, (12, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.6,
        (0, 0, 0), 4, cv2.LINE_AA,
    )
    cv2.putText(
        frame, label, (12, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.6,
        (255, 255, 255), 1, cv2.LINE_AA,
    )


def process_video(video_path):
    if not video_path:
        raise ValueError("Select a video first.")

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    run_dir = OUTPUT_DIR / uuid4().hex
    run_dir.mkdir(parents=True, exist_ok=True)

    output_video = run_dir / "pose.mp4"
    output_json = run_dir / "landmarks.json"
    records = []
    detected_frames = 0

    options = vision.PoseLandmarkerOptions(
        base_options=python.BaseOptions(
            model_asset_path=str(MODEL_PATH),
        ),
        running_mode=vision.RunningMode.VIDEO,
        num_poses=1,
        min_pose_detection_confidence=0.5,
        min_pose_presence_confidence=0.5,
        min_tracking_confidence=0.5,
    )

    with TemporaryDirectory(prefix="pose-") as temp_dir:
        normalized = Path(temp_dir) / "normalized.mp4"
        annotated = Path(temp_dir) / "annotated.mp4"

        run_ffmpeg([
            "-i", str(video_path),
            "-map", "0:v:0",
            "-vf", "fps=30,scale=-2:720",
            "-an",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            str(normalized),
        ])

        capture = cv2.VideoCapture(str(normalized))
        writer = None

        try:
            if not capture.isOpened():
                raise RuntimeError("Cannot open the normalized video.")

            width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

            writer = cv2.VideoWriter(
                str(annotated),
                cv2.VideoWriter_fourcc(*"mp4v"),
                FPS,
                (width, height),
            )

            if not writer.isOpened():
                raise RuntimeError("Cannot create the output video.")

            with vision.PoseLandmarker.create_from_options(options) as model:
                frame_index = 0

                while True:
                    success, frame = capture.read()
                    if not success:
                        break

                    timestamp_ms = round(frame_index * 1000 / FPS)
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    image = mp.Image(
                        image_format=mp.ImageFormat.SRGB,
                        data=rgb,
                    )

                    result = model.detect_for_video(image, timestamp_ms)

                    record = {
                        "frame_index": frame_index,
                        "timestamp_ms": timestamp_ms,
                        "landmarks": [],
                        "world_landmarks": [],
                    }

                    if result.pose_landmarks:
                        landmarks = result.pose_landmarks[0]
                        record["landmarks"] = serialize_landmarks(landmarks)

                        if result.pose_world_landmarks:
                            record["world_landmarks"] = serialize_landmarks(
                                result.pose_world_landmarks[0]
                            )

                        draw_pose(frame, landmarks)
                        detected_frames += 1

                    records.append(record)
                    writer.write(frame)
                    frame_index += 1

        finally:
            capture.release()
            if writer is not None:
                writer.release()

        if not records:
            raise RuntimeError("No video frames could be decoded.")

        run_ffmpeg([
            "-i", str(annotated),
            "-an",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(output_video),
        ])

    payload = {
        "schema_version": 1,
        "mediapipe_version": mp.__version__,
        "model": MODEL_PATH.name,
        "fps": FPS,
        "width": width,
        "height": height,
        "frame_count": len(records),
        "detected_frames": detected_frames,
        "coordinate_system": "normalized_image_and_estimated_world",
        "frames": records,
    }

    output_json.write_text(
        json.dumps(payload, ensure_ascii=False),
        encoding="utf-8",
    )

    summary = (
        f"Processed {len(records)} frames. "
        f"Pose detected in {detected_frames} frames."
    )

    return str(output_video), str(output_json), summary