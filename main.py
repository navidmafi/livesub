import subprocess
import threading
import logging
import signal

# import sys
import os
import time
import numpy as np


import cv2

import mediainfo

import videoutils

from fractions import Fraction

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(threadName)s %(levelname)s %(message)s",
)

shutdown_evt = threading.Event()


def handle_sigint(signum, frame):
    logging.info("SIGINT received: shutting down")
    shutdown_evt.set()
    ffmpeg_proc.kill()


signal.signal(signal.SIGINT, handle_sigint)

INPUT_URL = "https://kan11w.media.kan.org.il/hls/live/2105694/2105694/source1_1.8k/chunklist.m3u8"
# INPUT_URL = "/home/navid/Dev/ecnahad/3.mp4"

stream = mediainfo.get_video_info(INPUT_URL)
print(stream)
fps_str = stream["r_frame_rate"]
fps = float(Fraction(fps_str))
width, height = stream["width"], stream["height"]
bytes_per_frame = int(width * height * 3)
import os
import subprocess


# asr = ml.ASR()
sr = videoutils.SubtitleRenderer((width, height))
sr.update("Totally hebrew subtitle")


video_r, video_w = os.pipe()
audio_r, audio_w = os.pipe()

# fmt: off
ffmpeg_proc = subprocess.Popen([
    "ffmpeg", "-http_proxy" , "http://127.0.0.69:8889",  "-i", INPUT_URL,
    "-map", "0:v:0", "-f", "rawvideo", "-pix_fmt", "bgr24", f"pipe:{video_w}",
    "-map", "0:a:0", "-f", "wav", "-ar", "16000", "-ac", "1", f"pipe:{audio_w}"
], pass_fds=([video_w, audio_w]), close_fds=False)

audio_fp = os.fdopen(audio_r, "rb")

ffplay_proc = subprocess.Popen([
    "ffplay", "-f", "wav", "-ar", "16000", "-fflags", "nobuffer", "-probesize", "32", "-analyzeduration" ,"0", "-nodisp", "-"
], stdin=subprocess.PIPE)

def forward_audio():
    try:
        while not shutdown_evt.is_set():
            data = audio_fp.read(128)
            if not data:
                break
            try:
                ffplay_proc.stdin.write(data)
            except BrokenPipeError:
                # ffplay is gone—stop forwarding
                break
    finally:
        # ensure we don’t try to write after this
        try:
            ffplay_proc.stdin.close()
        except Exception:
            pass


threading.Thread(target=forward_audio, daemon=True).start()

video_fp = os.fdopen(video_r, "rb")
def consume_video():
    cv2.namedWindow("raw", cv2.WINDOW_NORMAL)

    frame_duration = 1.0 / fps
    last_frame_time = time.time()

    while not shutdown_evt.is_set():
        chunk = video_fp.read(bytes_per_frame)
        if not chunk:
            break  # pipe closed
        raw_frame = np.frombuffer(chunk, np.uint8).reshape((height, width, 3))
        proc_frame = sr.process_frame(raw_frame);
        cv2.imshow("raw", proc_frame)

        elapsed = time.time() - last_frame_time
        sleep_time = frame_duration - elapsed
        if sleep_time > 0:
            time.sleep(sleep_time - 0.001)
        last_frame_time = time.time()

        if cv2.waitKey(1) & 0xFF == ord("q"):
            shutdown_evt.set()
            break

    cv2.destroyAllWindows()

threading.Thread(target=consume_video, daemon=True).start()



try:
    ffmpeg_proc.wait()

except KeyboardInterrupt:
    ffmpeg_proc.terminate()
    ffplay_proc.terminate()
