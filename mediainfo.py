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
                "stream=width,height,r_frame_rate,pix_fmt",
                "-of",
                "json",
                "-http_proxy",
                "http://127.0.0.69:8889/",
                file_path,
            ],
            stdout=subprocess.PIPE,
            check=True,
            text=True,
        )

        probe = json.loads(result.stdout)
        stream = probe["streams"][0]

        return stream

    except Exception as e:
        print(f"Error: {e}")
        exit(1)
