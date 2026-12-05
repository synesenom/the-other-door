"""The test world's call log (app/test/world/calllog.py): several processes (each stand-in `claude`, the server) append to
one `calls.jsonl`, and a record must never be torn by another's append, or the journeys' strict reader fails on it."""

import json
import subprocess
import sys

from paths import REPO_ROOT

WORLD_DIR = REPO_ROOT / "app" / "test" / "world"

WRITER = """
import sys
sys.path.insert(0, sys.argv[1])
import calllog
from pathlib import Path
world, who = Path(sys.argv[2]), sys.argv[3]
for i in range(150):
    calllog.append(world, {"kind": "claude", "who": who, "i": i, "input": ("x" * 7000 + "\\n") * 6})
"""


def test_records_appended_by_many_processes_are_never_torn(tmp_path):
    procs = [subprocess.Popen([sys.executable, "-c", WRITER, str(WORLD_DIR), str(tmp_path), str(n)]) for n in range(6)]
    assert [p.wait(timeout=120) for p in procs] == [0] * 6
    lines = (tmp_path / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    records = [json.loads(line) for line in lines]
    assert len(records) == 6 * 150
    assert all(len(r["input"]) == 6 * 7001 for r in records)
