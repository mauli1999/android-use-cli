import shutil
import subprocess
from android_use.__main__ import run_preflight_checks


def test_run_preflight_checks_no_adb(monkeypatch):
    # Simulate git present, adb missing
    monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/git" if name == "git" else None)

    checks = run_preflight_checks()
    assert checks["git_available"] is True
    assert checks["adb_available"] is False
    assert checks["python_version_ok"] is True


def test_run_preflight_checks_with_adb(monkeypatch):
    # Simulate adb and git present
    monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/adb" if name == "adb" else "/usr/bin/git")

    class DummyCompleted:
        stdout = "List of devices attached\nemulator-5554\tdevice\n"

    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: DummyCompleted())

    checks = run_preflight_checks()
    assert checks["adb_available"] is True
    assert checks.get("adb_devices") == ["emulator-5554"]
    assert checks["git_available"] is True
