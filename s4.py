import stdutilv2


hls_url = "https://kan11w.media.kan.org.il/hls/live/2105694/2105694/source1_2.5k/chunklist.m3u8"

stream_downloader = stdutilv2.execute_piped(
    [
        "ffmpeg",
        # "-re",
        "-ss",
        "10",
        "-i",
        "/home/navid/Downloads/Dance of Sabzeruzz480.mp4",
        "-vcodec",
        "copy",
        "-acodec",
        "copy",
        "-f",
        "matroska",
        "-",
    ],
    True,
)

# stream_downloader = stdutil.execute_piped(
#     [
#         "ffmpeg",
#         "-i",
#         hls_url,
#         "-f",
#         "matroska",
#         "-",
#     ],
#     silent=True,
# )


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
    silent=False,
)
audio_play = stdutilv2.execute_piped(
    [
        "ffplay",
        "-i",
        "-",
        "-nodisp",
    ],
    silent=True,
)


# try:
#     while True:
#         assert stream_downloader.stdout
#         assert audio_conv.stdin
#         assert audio_conv.stdout
#         assert audio_play.stdin


#         # stdutil.route_data(audio_conv.stdout, debug_proc.stdin)

# except KeyboardInterrupt:
#     print("Process interrupted.")
# finally:
#     stream_downloader.stdout.close()

stdutilv2.route_pipeline(
    [
        lambda: stdutilv2.route_data(
            stream_downloader.stdout, audio_conv.stdin, 1024 * 512, id="Down -> conv"
        ),
        lambda: stdutilv2.route_data(
            audio_conv.stdout, audio_play.stdin, 8192, id="CONV -> play"
        ),
    ]
)
