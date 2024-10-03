import cv2
import ffmpeg
import numpy as np
import hlsinfo
import time
import threading
from lorem_text import lorem
import os
import subprocess

hls_url = "https://kan11w.media.kan.org.il/hls/live/2105694/2105694/source1_2.5k/chunklist.m3u8"

info = hlsinfo.get_video_info(hls_url)

fps = info["fps"]
width = info["width"]
height = info["height"]
frame_time = 1.0 / fps


# audio_read, audio_write = os.pipe()
# video_read, video_write = os.pipe()

ffmpeg_process = subprocess.Popen(
    [
        "ffmpeg",
        "-i",
        hls_url,
        "-f",
        "rawvideo",  # Video output format
        "-pix_fmt",
        "rgb24",  # Color format for OpenCV
        "pipe:0",
    ],
    stdout=subprocess.PIPE,
)


# ffmpeg_process.wait()
# audio_pipe = subprocess.PIPE  # Audio will be streamed to ffplay
# video_pipe = ffmpeg_process.stdout

# if video_pipe == None:
#     exit(1)


# if ffmpeg_process.stdout == None:
#     exit(1)

# ffplay_process = subprocess.Popen(
#     ["ffplay", "-nodisp", "-f", "s16le", "-ar", "44100", "-"], stdin=audio_pipe
# )


# while True:
#     # Read video frame
#     raw_frame = video_pipe.read(width * height * 3)  # 3 for RGB
#     if not raw_frame:
#         break  # Break if no more frames

#     # Convert raw bytes to numpy array
#     frame = np.frombuffer(raw_frame, np.uint8).reshape(height, width, 3)

#     # Display the video frame using OpenCV
#     cv2.imshow("Live Video", frame)

#     # Read audio data for ffplay
#     audio_data = ffmpeg_process.stdout.read(
#         44100 * 2 * 2
#     )  # 44100 samples, 2 channels, 2 bytes/sample
#     ffplay_process.stdin.write(audio_data)

#     # Exit on 'q' key press
#     if cv2.waitKey(1) & 0xFF == ord("q"):
#         break

# # Cleanup
# cv2.destroyAllWindows()
# ffmpeg_process.terminate()
# ffplay_process.terminate()


# info = hlsinfo.get_video_info(hls_url)


def process_frame(frame, text):
    # Convert the frame to RGB (OpenCV default format is BGR)
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Define the font and position for the text
    font = cv2.FONT_HERSHEY_SIMPLEX
    position = (50, 50)  # Adjust position based on needs
    font_scale = 1
    color = (255, 255, 255)  # White text
    thickness = 2

    # Overlay the text
    frame = cv2.putText(
        frame, text, position, font, font_scale, color, thickness, cv2.LINE_AA
    )

    return frame


sub_buffer = ""


def audio_extract():
    global sub_buffer
    # do things
    while True:
        sub_buffer = lorem.sentence()
        time.sleep(2)


def stream_and_overlay():
    # Read the HLS stream using FFmpeg

    while True:
        in_bytes = ffmpeg_process.stdout.read(width * height * 3)
        if not in_bytes:
            break

        # Convert bytes to numpy array (OpenCV frame)
        frame = np.frombuffer(in_bytes, np.uint8).reshape([height, width, 3])

        # Here you could pull live text data dynamically

        # Overlay text on frame
        frame = process_frame(frame, sub_buffer)

        # Display the frame (or re-encode and serve if needed)
        cv2.imshow("Live Video with Captions", frame)

        start_time = time.time()

        if cv2.waitKey(int(frame_time * 1000)) & 0xFF == ord("q"):
            break

        # Calculate the time to sleep to match the target FPS (compensate for processing time)
        elapsed_time = time.time() - start_time
        if elapsed_time < frame_time:
            time.sleep(frame_time - elapsed_time)


#     ffmpeg_process.stdout.close()
#     ffmpeg_process.wait()


video_thread = threading.Thread(target=stream_and_overlay)
audio_thread = threading.Thread(target=audio_extract)
video_thread.start()
audio_thread.start()

audio_thread.join()
video_thread.join()

# ffmpeg_process.destory()
cv2.destroyAllWindows()
