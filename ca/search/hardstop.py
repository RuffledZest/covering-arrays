"""Run a function in a child process with a hard wall-clock deadline (Phase 5a; generalises sat_ca.solve_hard).

- The parent kills the child at `deadline` (a time.time() value).
- The child starts a separate watchdog process that kills it WATCHDOG_GRACE_S after the deadline, so a child
  cannot outlive its budget even if the parent is killed. A watchdog thread would not work: SAT solvers
  called through python-sat hold the GIL (docs/phase-reports/phase-4.md).

`fn` must be a picklable top-level function; its return value must be picklable.
"""

from __future__ import annotations

import multiprocessing as mp
import time
from dataclasses import dataclass
from typing import Any, Callable

WATCHDOG_GRACE_S = 5.0


def _child(conn, fn, args, deadline):
    import os
    import subprocess
    import sys

    wait = max(0.0, deadline - time.time()) + WATCHDOG_GRACE_S
    dog = subprocess.Popen([sys.executable, "-I", "-c",
                            f"import os, time; time.sleep({wait:.1f}); os.kill({os.getpid()}, 9)"],
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        conn.send(("ok", fn(*args)))
    except Exception as e:  # report, do not hang the parent
        conn.send(("error", repr(e)))
    finally:
        conn.close()
        dog.kill()


@dataclass
class Job:
    proc: mp.Process
    conn: Any
    deadline: float
    started: float

    def poll(self) -> tuple[str, Any] | None:
        """("ok", value) / ("error", msg) when finished, ("killed", None) after the deadline, else None."""
        if self.conn.poll(0):
            try:
                out = self.conn.recv()
            except EOFError:
                out = ("error", f"child exited with code {self.proc.exitcode}")
            self.proc.join()
            return out
        if not self.proc.is_alive():
            self.proc.join()
            return ("error", f"child exited with code {self.proc.exitcode} and no result")
        if time.time() >= self.deadline:
            self.kill()
            return ("killed", None)
        return None

    def kill(self) -> None:
        if self.proc.is_alive():
            self.proc.kill()
        self.proc.join()

    @property
    def seconds(self) -> float:
        return time.time() - self.started


def start(fn: Callable, args: tuple, deadline: float) -> Job:
    parent, child = mp.Pipe(duplex=False)
    p = mp.Process(target=_child, args=(child, fn, args, deadline), daemon=True)
    started = time.time()
    p.start()
    child.close()
    return Job(p, parent, deadline, started)


def run(fn: Callable, args: tuple, deadline: float, poll_s: float = 0.2) -> tuple[str, Any, float]:
    """Blocking: (status, value, seconds)."""
    if deadline <= time.time():
        return ("killed", None, 0.0)
    job = start(fn, args, deadline)
    while True:
        out = job.poll()
        if out is not None:
            return (*out, job.seconds)
        job.conn.poll(min(poll_s, max(0.0, job.deadline - time.time())))
