import threading
import time
import numpy as np
import hlsinfo
import stdutilv2
import videoutils
from typing import IO
import ml

hls_url = "https://kan11w.media.kan.org.il/hls/live/2105694/2105694/source1_1.8k/chunklist.m3u8"


stream_downloader = stdutilv2.execute_piped(
    [
        "ffmpeg",
        "-i",
        hls_url,
        "-f",
        "matroska",
        "-",
    ],
    silent=True,
)


audio_conv = stdutilv2.execute_piped(
    [
        "ffmpeg",
        "-i",
        "-",
        "-f",
        "wav",
        # "-probesize",
        # "4096",
        "-c:a",
        "pcm_s16le",  # PCM signed 16-bit little-endian
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-",
    ],
    silent=True,
)
audio_play = stdutilv2.execute_piped(
    [
        "ffplay",
        "-i",
        "-",
        "-f",
        "wav",
        "-nodisp",
    ],
    silent=True,
)

video_conv = stdutilv2.execute_piped(
    [
        "ffmpeg",
        "-re",
        "-i",
        "-",
        "-f",
        "rawvideo",
        "-an",
        "-pix_fmt",
        "bgr24",
        "-",
    ],
    silent=True,
)

info = hlsinfo.get_video_info(hls_url)
print(info)
fps = info["fps"]
width = info["width"]
height = info["height"]
frame_time = 1.0 / fps

bps = height * width * 3


asrss = ml.ASR()

subbuf = ""


def sub(source: IO[bytes] | None):
    def _sub():
        while True:
            assert source
            print("processing sub")
            subbuf = asrss.process(source.read(4096))
            print(subbuf)

    thread = threading.Thread(target=_sub)
    thread.start()
    return thread


def display_video(source: IO[bytes] | None):
    def _display():
        # st = time.time()
        while True:
            assert source
            raw_image = source.read(bps)
            # print(f"reading {time.time() - st}")
            if not raw_image:
                break
            frame = np.frombuffer(raw_image, dtype=np.uint8).reshape(height, width, 3)
            processed_frame = sr.process_frame(frame, subbuf)
            cv2.imshow("Live Video with Captions", processed_frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        cv2.destroyAllWindows()

    thread = threading.Thread(target=_display)
    thread.start()
    return thread


sr = videoutils.SubtitleRenderer((width, height))

import cv2

stdutilv2.route_pipeline(
    [
        lambda: stdutilv2.route_data(
            stream_downloader.stdout,
            [audio_conv.stdin, video_conv.stdin],
            1024 * 512,
            id="Down -> conv",
        ),
        # lambda: stdutilv2.route_data(
        #     audio_conv.stdout, [audio_play.stdin], 16384, id="CONV -> play"
        # ),
        lambda: sub(audio_conv.stdout),
        lambda: display_video(video_conv.stdout),
    ]
)
