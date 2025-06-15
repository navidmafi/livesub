import subprocess
import threading
import queue
import logging
import signal
import sys
import pipeutils
import os
import pyaudio
import time
import av
import numpy as np
import cv2
import mediainfo
import videoutils
import ml
from fractions import Fraction

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(threadName)s %(levelname)s %(message)s",
)

shutdown_evt = threading.Event()


def handle_sigint(signum, frame):
    logging.info("SIGINT received: shutting down")
    shutdown_evt.set()


signal.signal(signal.SIGINT, handle_sigint)

INPUT_URL = "/home/navid/Dev/ecnahad/3.mp4"


ffplay_proc = subprocess.Popen(
    ["ffplay", "-f", "wav", "-ar", "16000", "-nodisp", "-"], stdin=subprocess.PIPE
)

container = av.open(INPUT_URL)
for packet in container.demux(video=0, audio=0):
    if packet.stream.type == "video":
        for frame in packet.decode():
            img = frame.to_ndarray(format="bgr24")
            cv2.imshow("raw", img)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                shutdown_evt.set()
                break
    elif packet.stream.type == "audio":
        raw = packet.to_ndarray()  # or frame.decode().to_ndarray()
        ffplay_proc.stdin.write(raw.tobytes())
        # handle BrokenPipeError as above
    if shutdown_evt.is_set():
        break
