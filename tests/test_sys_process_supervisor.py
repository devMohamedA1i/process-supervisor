import json
import sys

from sys_process_supervisor import ProcessSupervisor
from sys_process_supervisor.cli import main


def test_restart_exhaustion_and_stop():
    supervisor = ProcessSupervisor(
        [sys.executable, "-c", "import sys; sys.exit(3)"],
        max_restarts=2,
        base_backoff=0.01,
        stable_seconds=60,
    )
    supervisor.start()
    supervisor.process.wait()
    first = supervisor.ensure_running()
    assert first["status"] == "restarted"
    supervisor.process.wait()
    second = supervisor.ensure_running()
    assert second["status"] == "restarted"
    supervisor.process.wait()
    third = supervisor.ensure_running()
    assert third["status"] == "exhausted"


def test_graceful_stop():
    supervisor = ProcessSupervisor([sys.executable, "-c", "import time; time.sleep(30)"])
    supervisor.start()
    result = supervisor.stop(timeout=2.0)
    assert result["status"] == "terminated"


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] in {"restarted", "exhausted", "started"}
