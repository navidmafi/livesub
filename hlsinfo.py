import ffmpeg


def get_video_info(file_path) -> dict:
    try:
        # Probe the video file using ffprobe
        probe = ffmpeg.probe(file_path)

        # Extract the video stream info (assuming the first video stream)
        video_stream = next(
            stream for stream in probe["streams"] if stream["codec_type"] == "video"
        )

        # Get width, height, and fps
        width = int(video_stream["width"])
        height = int(video_stream["height"])
        fps = eval(video_stream["r_frame_rate"])  # Converts '30/1' like format to float

        return {"width": width, "height": height, "fps": fps}
    except Exception as e:
        print(f"Error: {e}")
        exit(1)
