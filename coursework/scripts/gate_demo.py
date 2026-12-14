"""Изолированные отрицательные контроли; рабочие исходники не меняются."""

import json
import os
import subprocess
import tempfile
from pathlib import Path

root = Path.cwd()
results = []
with tempfile.TemporaryDirectory() as directory:
    target = Path(directory)
    (target / "sample.py").write_text("def unused():\n    return 7\ndef used():\n    return 1\n")
    (target / "test_sample.py").write_text(
        "import sample\ndef test_smoke():\n    assert sample.used() == 1\n"
    )
    (target / "test_broken.py").write_text("def test_broken():\n    assert 1 == 2\n")
    commands = [
        ("unit-failure", ["uv", "run", "--project", str(root), "pytest", "test_broken.py"]),
        (
            "coverage-under-80",
            [
                "uv",
                "run",
                "--project",
                str(root),
                "pytest",
                "-o",
                "addopts=",
                "test_sample.py",
                "--cov=sample",
                "--cov-fail-under=80",
                "--cov-config=/dev/null",
            ],
        ),
    ]
    (target / "critical.json").write_text(json.dumps({"results": [{"issue_severity": "CRITICAL"}]}))
    commands.append(
        (
            "critical-vulnerability",
            [
                "uv",
                "run",
                "--project",
                str(root),
                "python",
                str(root / "coursework/scripts/security_gate.py"),
                str(target / "critical.json"),
            ],
        )
    )
    for name, command in commands:
        run = subprocess.run(
            command, check=False, cwd=target, capture_output=True, text=True, env=os.environ.copy()
        )
        results.append(
            {
                "gate": name,
                "returncode": run.returncode,
                "build_allowed": run.returncode == 0,
                "output": run.stdout + run.stderr,
            }
        )
Path("coursework/evidence/gate-controls.json").write_text(
    json.dumps(results, ensure_ascii=False, indent=2)
)
assert all(item["returncode"] != 0 for item in results)
print("Все три отрицательных контроля блокируют продолжение")
