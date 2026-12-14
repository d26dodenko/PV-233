"""Измерения исходника и фактического coverage JSON, без константных процентов."""

import json
from pathlib import Path

from radon.complexity import cc_visit
from radon.raw import analyze

source = Path("coursework/budget/ledger.py").read_text()
coverage = json.loads(Path("artifacts/coverage.json").read_text())
files = coverage["files"]
selected = next(value for name, value in files.items() if name.endswith("budget/ledger.py"))
result = {
    "project": "Учёт расходов",
    "loc": analyze(source).loc,
    "sloc": analyze(source).sloc,
    "complexity": {item.name: item.complexity for item in cc_visit(source)},
    "coverage": selected["summary"],
    "known_defects": 0,
    "defect_scope": "только выполненный набор тестов",
    "reaction_time": None,
}
Path("coursework/evidence/budget-metrics.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2)
)
print(json.dumps(result, ensure_ascii=False, indent=2))
