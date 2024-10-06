import io
import os
import subprocess
import sys
import threading
import time
import typing_extensions as types
from typing import IO


def execute_piped(command: list[str], buf: int = -1, silent=False):
    sub = subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL if silent else sys.stdout,
        bufsize=buf,
    )
    # os.set_blocking(sub.stdout.fileno(), False)
    return sub


def dummy_consumer(src: IO[bytes]):
    print("consuming dummy")
    chunk = src.read(-1)
    # if not chunk:
    # return


# def route_in_thread(src, dest, chunk_size=1024 * 32, id=None):
#     threading.Thread(
#         target=route_data_loop, args=(src, dest, chunk_size, id), daemon=True
#     ).start()


# def route_data_loop(src: IO[bytes], dest: IO[bytes], chunk_size=1024 * 32, id=None):
#     while True:
#         print("lkjasf")
#         route_data(src, dest, chunk_size, id)


def route_pipeline(pl: list[types.Callable[[], int]]):
    while True:
        for router in pl:
            ret = router()
            if ret:
                # print("ret 1")
                break


class EndOfFileException(Exception):
    pass


def route_data(src: IO[bytes], dest: IO[bytes], chunk_size: int, id=None) -> int:
    print(f"\n reading {id}\n")
    chunk = src.read(chunk_size)
    print(f"\n read {len(chunk)}\n")
    if not chunk:
        raise EndOfFileException()
    print(f"\n writing {id}\n")
    dest.write(chunk)
    print(f"\n wrote {id}\n")
    dest.flush()
    print(f"\n flushed {id}\n")
    return 0


def stdoutConsumer(command: list, bufsize: int, callback: types.Callable):
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    buffer = b""
    if not proc.stdout:
        exit(1)

    while True:

        chunk = proc.stdout.read(bufsize)
        if not chunk:
            print("WARN: drained out buffer")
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
