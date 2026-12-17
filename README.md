# sys-process-supervisor

Lightweight multi-process supervisor with crash restarts, exponential backoff, stable-run reset, and graceful SIGTERM shutdown. A Python package for systems utilities, schedulers, and process management that runs locally, with a test suite designed to pass completely offline.

## Problem

Children die; supervisors restart them sanely. This supervisor tracks exits, backs off exponentially up to a cap, resets counters after stable runs, and terminates cleanly.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Supervise a flaky command:

```bash
sys-process-supervisor python3 -c "import sys; sys.exit(3)" --json
```

3. Python API:

```bash
python3 -c "from sys_process_supervisor import ProcessSupervisor; s=ProcessSupervisor(['sleep', '5']); s.start(); print(s.stop())"
```

## Architecture

`ensure_running()` polls the child: running → ok, just-exited → backoff sleep + restart until `max_restarts`, stable uptime resets the counter. `stop()` SIGTERMs, escalating to SIGKILL after timeout.

## Usage

```python
from sys_process_supervisor import ProcessSupervisor

supervisor = ProcessSupervisor(["python3", "worker.py"])
supervisor.start()
print(supervisor.ensure_running())
```

CLI flags: positional `command...`, `--max-restarts`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
