import os
import subprocess
import threading
import time
from typing import IO


def execute_piped(command, silent=False, blocking=True):
    sub = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL if silent else None,
        stdin=subprocess.PIPE,
    )
    os.set_blocking(sub.stdin.fileno(), blocking)
    os.set_blocking(sub.stdout.fileno(), blocking)
    return sub


def route_data(
    source: IO[bytes] | None,
    destinations: list[IO[bytes] | None],
    buffer_size: int,
    id=None,
):
    def _route():
        assert source
        while True:
            data = source.read(buffer_size)
            if not data:
                if os.get_blocking(source.fileno()):
                    break
                else:
                    continue
            for dest in destinations:
                assert dest
                dest.write(data)
                dest.flush()
        for dest in destinations:
            assert dest
            dest.close()

    thread = threading.Thread(target=_route)
    thread.start()
    return thread


def route_pipeline(routes):
    threads = [route() for route in routes]
    for thread in threads:
        thread.join()


def throttle(bytes_received: int, bytes_per_second: int):
    time_to_sleep = bytes_received / bytes_per_second
    time.sleep(time_to_sleep)
