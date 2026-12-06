"""The one append to `<world>/calls.jsonl`, shared by every process of the world (each stand-in `claude`, up to four at
once, and the server): a record is written whole, in one call, under an exclusive lock, so appends of separate
processes never interleave (on Windows they are not atomic, and a long line can be split into several writes)."""

import json
import os
import sys
from pathlib import Path


def append(world: Path, record: dict) -> None:
    data = (json.dumps(record, default=str) + "\n").encode("utf-8")
    lock = os.open(Path(world) / "calls.lock", os.O_RDWR | os.O_CREAT)
    try:
        if sys.platform == "win32":
            import msvcrt

            while True:
                try:
                    os.lseek(lock, 0, os.SEEK_SET)
                    msvcrt.locking(lock, msvcrt.LK_LOCK, 1)  # waits ~10 s, then raises: tried again
                    break
                except OSError:
                    continue
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
        fd = os.open(Path(world) / "calls.jsonl", os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            os.write(fd, data)
        finally:
            os.close(fd)
    finally:
        os.close(lock)  # closing releases the lock
