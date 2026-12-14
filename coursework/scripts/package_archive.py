"""Сборка комплекта по явному списку: без git, окружений, БД и runtime-токенов."""

import hashlib
import html
import re
import zipfile
from pathlib import Path

from markdown_it import MarkdownIt

root = Path(__file__).resolve().parents[2]
markdown = MarkdownIt("commonmark", {"html": False}).enable("table")
reports = [
    root / path
    for path in (
        "TestingPS/Laba-1/report.md",
        "TestingPS/Laba-2/report.md",
        "TestingPS/Laba-2/results.md",
        "TestingPS/Laba-3/report.md",
        "Specification/Laba-1/report.md",
        "Specification/Total/report.md",
        "Specification/Total/technical-specification.md",
        "Specification/Total/kanban.md",
    )
]
parts = []
for index, path in enumerate(reports, 1):
    body = markdown.render(path.read_text())

    # Относительные ссылки отдельных отчётов приводятся к корню комплекта.
    def rewrite(match, source_path=path):
        href = match[1]
        if href.startswith(("https:", "http:", "#")):
            return match[0]
        resolved = (source_path.parent / href).resolve()
        relative = resolved.relative_to(root).as_posix()
        return f'href="{html.escape(relative, quote=True)}"'

    body = re.sub(r'href="([^"]+)"', rewrite, body)
    parts.append(
        f'<section id="report-{index}"><p class="source">{path.relative_to(root)}</p>{body}</section>'
    )
nav = " ".join(
    f'<a href="#report-{i}">{html.escape(path.parent.name + ": " + path.stem)}</a>'
    for i, path in enumerate(reports, 1)
)
style = """
body{font:16px/1.6 Georgia,serif;color:#243b32;background:#f1eee5;margin:0}
main{max-width:1180px;margin:auto;padding:40px}nav{padding:24px;background:#203c30;color:#fff}
nav a{color:inherit;margin:10px;display:inline-block}section{background:#fffef9;padding:40px;margin-bottom:32px}
h1,h2,h3{font-family:Arial,sans-serif;line-height:1.25}h1{font-size:30px;color:#8f4329}
table{border-collapse:collapse;display:block;overflow:auto;font:14px/1.5 Arial,sans-serif}
th,td{border:1px solid #bbb;padding:8px;vertical-align:top}th{background:#e2e8db}
a{color:#8f4329}pre{white-space:pre-wrap;background:#eef0e8;padding:18px}code{font-size:13px}
.source{font:12px Arial;color:#747568}@media print{body{background:white}nav{display:none}main{padding:0}section{break-before:page;padding:0}table{font-size:10px}a{color:inherit}}
"""
(root / "REPORTS.html").write_text(
    '<!doctype html><html lang="ru"><meta charset="utf-8"><title>Лабораторные · Краснобриж Д. О.</title><style>'
    + style
    + "</style><nav>"
    + nav
    + "</nav><main>"
    + "".join(parts)
    + "</main></html>"
)
selected = [
    root / path
    for path in (
        "README.md",
        "UPLOAD.md",
        "REPORTS.html",
        "pyproject.toml",
        "uv.lock",
        "package.json",
        "package-lock.json",
        ".gitignore",
    )
]
for directory in ("Specification", "TestingPS", "coursework", ".github"):
    selected.extend(
        path
        for path in (root / directory).rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and path.name != ".DS_Store"
    )
destination = root / "dist"
destination.mkdir(exist_ok=True)
archive = destination / "PV-233_Krasnobrizh_Dmitry.zip"
with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as output:
    for path in sorted(set(selected)):
        output.write(path, "PV-233_Krasnobrizh_Dmitry/" + path.relative_to(root).as_posix())
with zipfile.ZipFile(archive) as check:
    assert check.testzip() is None
    assert not any(
        "/.git/" in name or "node_modules" in name or name.endswith(".db")
        for name in check.namelist()
    )
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
(archive.with_suffix(".zip.sha256")).write_text(f"{digest}  {archive.name}\n")
print(f"{archive}: {archive.stat().st_size} bytes, {len(selected)} files, SHA256 {digest}")
