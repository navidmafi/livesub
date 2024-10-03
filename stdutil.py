import subprocess
import time

import typing_extensions as types


def stdoutConsumer(command: list, bufsize: int, callback: types.Callable):
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    buffer = b""
    if not proc.stdout:
        exit(1)

    while True:

        chunk = proc.stdout.read(bufsize)
        if not chunk:
            break
        buffer += chunk
        callback(buffer)
        buffer = b""

    proc.stdout.close()
    proc.wait()


def throttle(buffer: bytes, bytes_per_second: int):
    bytes_received = len(buffer)
    time_to_sleep = bytes_received / bytes_per_second
    time.sleep(time_to_sleep)
