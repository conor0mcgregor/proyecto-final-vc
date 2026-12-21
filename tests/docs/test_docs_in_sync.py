"""La documentación generada está sincronizada con su fuente y el repositorio respeta las reglas de diseño."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "documentation" / "tools" / "build_docs.py"
PROJECT = ROOT / "documentation" / "source" / "project.json"

SERVICE_PACKAGES = {
    "services/video/src": "vc_video",
    "services/vision/src": "vc_vision",
    "services/analytics/src": "vc_analytics",
    "dashboard/src": "vc_dashboard",
}


def _walk(nodes):
    for n in nodes:
        yield n
        yield from _walk(n.get("children", []))


def test_generated_docs_are_up_to_date():
    """Si falla: ejecutar `python documentation/tools/build_docs.py` y hacer commit de los cambios."""
    result = subprocess.run(
        [sys.executable, str(BUILD), "--check"], capture_output=True, text=True, encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_repo_tree_paths_exist():
    data = json.loads(PROJECT.read_text(encoding="utf-8"))
    missing = [
        n["path"]
        for n in _walk(data["repo_tree"])
        if not n.get("planned") and not (ROOT / n["path"]).exists()
    ]
    assert not missing, f"Rutas del árbol (no 'planned') que no existen: {missing}"


def test_all_project_markdown_links_resolve():
    link = re.compile(r"\]\((?!https?:|#|mailto:)([^)\s#]+)")
    files = [ROOT / "README.md", *sorted((ROOT / "documentation").glob("*.md")), ROOT / "data" / "fixtures" / "README.md"]
    broken = []
    for f in files:
        for target in link.findall(f.read_text(encoding="utf-8")):
            if not (f.parent / target).resolve().exists():
                broken.append(f"{f.relative_to(ROOT)} -> {target}")
    # guia_anotacion.md es un entregable futuro de VID-04
    broken = [b for b in broken if "guia_anotacion" not in b]
    assert not broken, broken


@pytest.mark.parametrize("src_root,own", SERVICE_PACKAGES.items())
def test_services_do_not_import_each_other(src_root, own):
    others = set(SERVICE_PACKAGES.values()) - {own}
    pattern = re.compile(r"^\s*(?:from|import)\s+(%s)\b" % "|".join(others), re.M)
    offenders = []
    for py in (ROOT / src_root).rglob("*.py"):
        if pattern.search(py.read_text(encoding="utf-8")):
            offenders.append(str(py.relative_to(ROOT)))
    assert not offenders, f"{own} importa otro servicio: {offenders}"


def test_html_is_offline():
    html = ROOT / "documentation" / "arquitectura_y_reparto.html"
    if not html.exists():
        pytest.skip("HTML aún no generado")
    text = html.read_text(encoding="utf-8")
    external = re.findall(r"""(?:src|href)\s*=\s*["'](https?://[^"']+)""", text)
    external += re.findall(r"""url\(\s*["']?(https?://[^)"']+)""", text)
    external += re.findall(r"""@import\s+["']?(https?://[^"';]+)""", text)
    assert not external, f"El HTML referencia recursos externos: {external}"
