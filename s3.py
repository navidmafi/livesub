import cv2
import ffmpeg
import numpy as np
import hlsinfo
import time
import threading
from lorem_text import lorem
import os
import subprocess
import stdutil
import videoutils

# import ml

hls_url = "https://kan11w.media.kan.org.il/hls/live/2105694/2105694/source1_2.5k/chunklist.m3u8"


ffmpeg_command = [
    "ffmpeg",
    "-i",
    hls_url,
    "-f",
    "rawvideo",  # Video output format
    "-an",
    "-pix_fmt",
    "bgr24",  # Color format for OpenCV
    "-",
]

info = hlsinfo.get_video_info(hls_url)
print(info)
fps = info["fps"]
width = info["width"]
height = info["height"]
frame_time = 1.0 / fps

video_frame_size = width * height * 3


sr = videoutils.SubtitleRenderer((width, height))


def consume(buffer: bytes):
    frame = np.frombuffer(buffer, np.uint8).reshape([height, width, 3])
    processed_frame = sr.process_frame(
        frame,
        "لورم ایپسوم متن ساختگی با تولید سادگی نامفهوم از صنعت چاپ و با استفاده از طراحان گرافیک است. چاپگرها و متون بلکه روزنامه و مجله در ستون و سطرآنچنان که لازم است و برای شرایط فعلی تکنولوژی مورد نیاز و کاربردهای متنوع با هدف بهبود ابزارهای کاربردی می باشد",
    )
    cv2.imshow("Live Video with Captions", processed_frame)
    cv2.waitKey(1)
    stdutil.throttle(buffer, height * width * 3 * fps)


ffmpeg_consumer_thread = threading.Thread(
    target=stdutil.stdoutConsumer, args=(ffmpeg_command, video_frame_size, consume)
)


ffmpeg_consumer_thread.start()
ffmpeg_consumer_thread.join()
