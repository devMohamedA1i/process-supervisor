"""CLI for sys-process-supervisor."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import ProcessSupervisor


def build_parser():
    p = argparse.ArgumentParser(
        prog="sys-process-supervisor", description="Supervise a child process."
    )
    p.add_argument("command", nargs="*", help="command to supervise (demo sleeper if omitted)")
    p.add_argument("--max-restarts", type=int, default=3)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    command = args.command or [sys.executable, "-c", "import sys; sys.exit(3)"]
    supervisor = ProcessSupervisor(command, max_restarts=args.max_restarts, base_backoff=0.01)
    supervisor.start()
    supervisor.process.wait(timeout=5)
    result = supervisor.ensure_running()
    result["events"] = supervisor.events
    supervisor.stop(timeout=1.0)
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
