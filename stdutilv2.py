import subprocess
import threading
from typing import IO


def execute_piped(command, silent=False):
    return subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL if silent else None,
        stdin=subprocess.PIPE,
    )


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
                break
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
