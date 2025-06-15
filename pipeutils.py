import threading


def stream_tee(reader_proc, target_procs):
    def tee():
        while True:
            chunk = reader_proc.stdout.read(4096)
            if not chunk:
                break
            for proc in target_procs:
                try:
                    proc.stdin.write(chunk)
                except BrokenPipeError:
                    continue
        for proc in target_procs:
            try:
                proc.stdin.close()
            except Exception:
                pass

    t = threading.Thread(target=tee, daemon=True)
    t.start()
    return t
