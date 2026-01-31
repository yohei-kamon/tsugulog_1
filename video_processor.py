import cv2
import mediapipe as mp
import numpy as np
import os
from models import Post, db

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils


def background_analyze_task(post_id, v1_path, v2_path, out_path, out_filename):
    """
    バックグラウンドで実行される解析メインタスク
    """
    try:
        # 動画解析の実行
        success = _run_opencv_analysis(v1_path, v2_path, out_path)

        if success:
            # 解析が終わったらデータベースを更新（新しい接続で実行）
            with db.bind_ctx([Post]):
                post = Post.get_by_id(post_id)
                post.analyzed_file_path = out_filename
                post.save()
            print(f"Task Completed: Post {post_id}")
    except Exception as e:
        print(f"Task Failed: {str(e)}")


def _run_opencv_analysis(video1_path, video2_path, output_filename):
    """
    OpenCVの実処理（前回の修正版ロジック）
    """
    cap1 = cv2.VideoCapture(video1_path, cv2.CAP_FFMPEG)
    cap2 = cv2.VideoCapture(video2_path, cv2.CAP_FFMPEG)

    fps = cap1.get(cv2.CAP_PROP_FPS)
    if fps <= 0 or fps > 100:
        fps = 30.0

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_filename, fourcc, fps, (1280, 720))

    with mp_pose.Pose(min_detection_confidence=0.5, model_complexity=1) as pose:
        while True:
            ret1, frame1 = cap1.read()
            ret2, frame2 = cap2.read()
            if not ret1 or not ret2:
                break

            f1 = cv2.resize(frame1, (640, 720))
            f2 = cv2.resize(frame2, (640, 720))

            # Mediapipe 解析
            res1 = pose.process(cv2.cvtColor(f1, cv2.COLOR_BGR2RGB))
            res2 = pose.process(cv2.cvtColor(f2, cv2.COLOR_BGR2RGB))

            if res1.pose_landmarks and res2.pose_landmarks:
                mp_drawing.draw_landmarks(f1, res1.pose_landmarks, mp_pose.POSE_CONNECTIONS)
                mp_drawing.draw_landmarks(f2, res2.pose_landmarks, mp_pose.POSE_CONNECTIONS)

                # 差分の描画（例：右手首）
                lm1 = res1.pose_landmarks.landmark[16]
                lm2 = res2.pose_landmarks.landmark[16]
                dist = np.sqrt((lm1.x - lm2.x) ** 2 + (lm1.y - lm2.y) ** 2)
                color = (0, 0, 255) if dist > 0.15 else (0, 255, 0)
                cv2.putText(f1, f"Diff: {dist:.3f}", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
                cv2.line(
                    f1, (int(lm1.x * 640), int(lm1.y * 720)), (int(lm2.x * 640), int(lm2.y * 720)), color, 3
                )

            combined = np.hstack((f1, f2))
            out.write(combined)

    cap1.release()
    cap2.release()
    out.release()
    return True
