"""Проверка JSON Bandit. Ненулевой код для HIGH/CRITICAL или неизвестного формата."""

import json
import sys
from pathlib import Path


def check(report):
    findings = report["results"]
    return not any(item["issue_severity"].upper() in {"HIGH", "CRITICAL"} for item in findings)


if __name__ == "__main__":
    try:
        accepted = check(json.loads(Path(sys.argv[1]).read_text()))
    except (KeyError, ValueError, OSError, TypeError, IndexError):
        accepted = False
    print("Security gate:", "PASS" if accepted else "BLOCK")
    sys.exit(0 if accepted else 1)
