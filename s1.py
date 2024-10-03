import cv2
import ffmpeg
import numpy as np
import time
import subprocess
import faster_whisper


# model = faster_whisper.WhisperModel('faster-whisper-v2-d4')
m3u8_url = "https://kan11w.media.kan.org.il/hls/live/2105694/2105694/source1_2.5k/chunklist.m3u8"


def get_fps(stream_url):
    command = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=r_frame_rate",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        stream_url,
    ]

    try:
        # Execute the command and capture the output
        result = subprocess.run(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )

        # Check for errors
        if result.stderr:
            print("Error:", result.stderr)
            return None

        # Parse the output to calculate FPS
        fps_fraction = result.stdout.strip()
        if fps_fraction:
            return fps_fraction.split("/")[0]

        return None
    except Exception as e:
        print("An error occurred:", e)
        return None


fps = get_fps(m3u8_url)

print(fps)
cap = cv2.VideoCapture(m3u8_url, cv2.CAP_FFMPEG)

# Buffer to hold audio data (2 seconds)
audio_buffer = b""


# Function to extract audio and process it
def extract_audio_frame():
    global audio_buffer
    process = (
        ffmpeg.input(m3u8_url)
        .output("pipe:", format="wav", acodec="pcm_s16le", ac=1, ar="16000")
        .run_async(pipe_stdout=True)
    )
    start_time = time.time()

    # Start ffplay for audio playback
    ffplay_process = subprocess.Popen(
        ["ffplay", "-i", "pipe:0", "-nodisp", "-autoexit"], stdin=subprocess.PIPE
    )

    while True:
        in_bytes = process.stdout.read(4096)
        if not in_bytes:
            exit(1)

        ffplay_process.stdin.write(in_bytes)
        ffplay_process.stdin.flush()

        audio_buffer += in_bytes

        # If we have accumulated 2 seconds of audio (16000 samples per second * 2)
        if len(audio_buffer) >= 128000:
            # Send to the Whisper model for transcription
            audio_np = np.frombuffer(audio_buffer, dtype=np.int16)
            # Reset buffer
            audio_buffer = b""

            # Transcribe audio
            segments, _ = model.transcribe(audio_np, language="he")
            texts = [s.text for s in segments]
            transcribed_text = " ".join(texts)
            print(f"Transcribed text: {transcribed_text}")

            # Write audio to ffplay stdin

        # Every 2 seconds, reset buffer
        if time.time() - start_time > 2:
            start_time = time.time()


# Function to display video frames
def display_video():
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imshow("HLS Stream", frame)

        # Break the loop if the user presses 'q'
        if cv2.waitKey(int(1000 / 30)) & 0xFF == ord("q"):
            break


# Run audio extraction and video display in parallel
import threading

# audio_thread = threading.Thread(target=extract_audio_frame)
video_thread = threading.Thread(target=display_video)

# audio_thread.start()
video_thread.start()

# audio_thread.join()
video_thread.join()

# Clean up
cap.release()
cv2.destroyAllWindows()
