import subprocess
import json


def get_video_info(file_path) -> dict:
    try:
        # Run ffprobe command and capture output as JSON
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height,r_frame_rate",
                "-of",
                "json",
                "-http_proxy http://127.0.0.69:8889/",
                file_path,
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=True,
            text=True,
        )

        # Parse the JSON output
        probe = json.loads(result.stdout)
        stream = probe["streams"][0]

        # Extract values
        width = int(stream["width"])
        height = int(stream["height"])
        fps_str = stream["r_frame_rate"]
        fps = eval(fps_str)  # e.g. "30000/1001" to float

        return {"width": width, "height": height, "fps": fps}

    except Exception as e:
        print(f"Error: {e}")
        exit(1)
