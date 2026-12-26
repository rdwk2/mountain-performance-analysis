"""Clôtures d'import de l'interface (``0011``, ``0016`` ; § 6.1 et § 8.2 du brief M5-1).

Dans ``src/mountain_perf/ui/`` et ``tests/test_ui_*.py``, l'exemption de
``per-file-ignores`` lève toute la règle TID251 : ni pandas, ni numpy, ni altair, ni
pyarrow n'y sont plus bannis par ``ruff``. Leur clôture est donc ici. Ce fichier tourne
sans l'extra ``tableau`` : il n'importe pas Streamlit.
"""

from __future__ import annotations

import ast
import subprocess
import sys
import tomllib
from pathlib import Path

import mountain_perf
from test_backtest_metrics_reuse import _imported_modules, _package

SOURCE = Path(mountain_perf.__file__).parent
UI = SOURCE / "ui"
TESTS = Path(__file__).parent
ROOT = TESTS.parent
STDLIB = set(sys.stdlib_module_names) | {"__future__"}
RUNS_BACKTEST_MODULES = (
    "mountain_perf.backtest.calendar",
    "mountain_perf.backtest.geometry",
    "mountain_perf.backtest.matching",
    "mountain_perf.backtest.passages",
    "mountain_perf.backtest.scoring",
    "mountain_perf.backtest.segments",
)
"""Les modules purs de ``backtest/`` que ``runs.py`` peut importer (M5-2)."""
PISTE_PAGES = ("recuperation.py", "montee.py", "q1.py", "q2.py", "piste.py")
"""Les modules de la piste analyse (ses pages, et depuis AN4-1 ``piste.py``) (AN2-3,
AN3-5, AN4-1, AN4-2b), chemins sous ``ui/`` : eux seuls peuvent importer
``mountain_perf.analyse``, et seulement dans leurs fonctions ;
``mountain_perf.backtest`` leur reste refusé."""


def _imports(path: Path, package: str) -> set[str]:
    """Les modules importés par le fichier ``path``, imports relatifs résolus depuis
    ``package``."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return set(_imported_modules(tree, package))


def _source_imports(path: Path) -> set[str]:
    return _imports(path, _package(path))


def _top(modules: set[str]) -> set[str]:
    return {module.split(".")[0] for module in modules}


def _test_modules() -> set[str]:
    """Les modules de premier niveau de ``tests/`` : un fichier ``tests/<nom>.py`` ou un
    dossier ``tests/<nom>/``, relevés dans le dossier (précision 2 de la relecture du
    plan)."""
    return {
        path.stem if path.is_file() else path.name
        for path in TESTS.iterdir()
        if (path.is_file() and path.suffix == ".py")
        or (path.is_dir() and path.name.isidentifier() and path.name != "__pycache__")
    }


def test_only_the_interface_imports_streamlit() -> None:
    importers = sorted(
        path.relative_to(SOURCE).as_posix()
        for path in SOURCE.rglob("*.py")
        if "streamlit" in _top(_source_imports(path))
    )
    assert importers
    assert all(importer.startswith("ui/") for importer in importers), importers


def test_the_interface_imports_only_stdlib_the_library_and_streamlit() -> None:
    modules = sorted(UI.rglob("*.py"))
    assert modules
    for path in modules:
        outside = _top(_source_imports(path)) - STDLIB
        assert outside <= {"mountain_perf", "streamlit"}, (path.name, outside)


def test_interface_tests_import_only_what_they_are_allowed() -> None:
    allowed = {"pytest", "hypothesis", "mountain_perf", "streamlit"} | _test_modules()
    files = sorted(TESTS.glob("test_ui_*.py"))
    assert Path(__file__) in files
    for path in files:
        outside = _top(_imports(path, "tests")) - STDLIB
        assert outside <= allowed, (path.name, outside - allowed)


def _module_name(path: Path) -> str:
    """Le nom du module d'un fichier de ``src/`` : ``mountain_perf.backtest`` pour
    ``backtest/__init__.py``, ``mountain_perf.cli`` pour ``cli.py``."""
    parts = path.relative_to(SOURCE).with_suffix("").parts
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(("mountain_perf", *parts))


def _extra_files() -> set[Path]:
    """Les fichiers de la bibliothèque que ``per-file-ignores`` exempte de ``TID251`` :
    ceux qui importent un extra (``ingest/fit.py``, ``analyse/parquet.py``,
    ``analyse/plot.py``, tout ``ui/``)."""
    with (ROOT / "pyproject.toml").open("rb") as stream:
        ignores = tomllib.load(stream)["tool"]["ruff"]["lint"]["per-file-ignores"]
    source = SOURCE.resolve()
    return {
        path.resolve()
        for pattern, rules in ignores.items()
        if "TID251" in rules
        for path in ROOT.glob(pattern)
        if path.resolve().is_relative_to(source)
    }


def _loaded_imports(path: Path) -> set[str]:
    """Les modules qu'un fichier importe à son chargement — ses imports de premier
    niveau (``tree.body``), pas ceux d'une fonction —, plus ``paquet.nom`` pour chaque
    ``from paquet import nom``."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    top = ast.Module(
        body=[n for n in tree.body if isinstance(n, ast.Import | ast.ImportFrom)],
        type_ignores=[],
    )
    found = _imported_modules(top, _package(path))
    return set(found) | {f"{m}.{name}" for m, names in found.items() for name in names}


def _modules_without_extras() -> list[str]:
    """Tous les modules de la bibliothèque, sauf ceux qui chargent un extra : les
    fichiers de ``_extra_files``, puis, de proche en proche jusqu'à ce que l'ensemble
    ne bouge plus, chaque module qui en importe un à son chargement (piège 15 du brief
    M5-2 : ``ingest/export.py`` importe ``ingest/fit.py``)."""
    paths = sorted(SOURCE.rglob("*.py"))
    names = {path: _module_name(path) for path in paths}
    extra = _extra_files()
    excluded = {names[path] for path in paths if path.resolve() in extra}
    changed = True
    while changed:
        changed = False
        for path in paths:
            if names[path] not in excluded and _loaded_imports(path) & excluded:
                excluded.add(names[path])
                changed = True
    return [names[path] for path in paths if names[path] not in excluded]


def test_the_library_loads_without_streamlit_pandas_or_numpy() -> None:
    """Dans un processus neuf : la bibliothèque, la CLI comprise, ne charge ni
    Streamlit ni ce qu'il installe. La liste est dérivée du paquet (M5-2) : tous ses
    modules, sauf ceux qui chargent un extra."""
    modules = _modules_without_extras()
    assert "mountain_perf.outing_views" in modules
    assert "mountain_perf.cli" in modules
    assert "mountain_perf.ui.app" not in modules
    assert "mountain_perf.ingest.export" not in modules
    code = (
        "import importlib, sys\n"
        f"for name in {modules!r}: importlib.import_module(name)\n"
        "print(sorted({m.split('.')[0] for m in sys.modules} "
        "& {'streamlit', 'pandas', 'numpy'}))\n"
    )
    out = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert out.stdout.strip() == "[]"


def _refused(path: Path) -> tuple[str, ...]:
    """Les paquets qu'un module d'``ui/`` ne peut pas importer : ``backtest`` partout,
    ``analyse`` hors des pages de la piste (``PISTE_PAGES``)."""
    if path.relative_to(UI).as_posix() in PISTE_PAGES:
        return ("mountain_perf.backtest",)
    return ("mountain_perf.backtest", "mountain_perf.analyse")


def test_the_interface_imports_neither_backtest_nor_analyse() -> None:
    for path in sorted(UI.rglob("*.py")):
        for module in _source_imports(path):
            assert not module.startswith(_refused(path)), (path.name, module)


def _all_imports(path: Path) -> set[str]:
    """Les modules qu'un fichier importe, au premier niveau comme dans ses fonctions,
    plus ``paquet.nom`` pour chaque ``from paquet import nom``."""
    found = _imported_modules(
        ast.parse(path.read_text(encoding="utf-8")), _package(path)
    )
    return set(found) | {f"{m}.{name}" for m, names in found.items() for name in names}


def _is_analyse(module: str) -> bool:
    return module == "mountain_perf.analyse" or module.startswith(
        "mountain_perf.analyse."
    )


def test_the_piste_pages_exist_and_import_analyse_in_functions_only() -> None:
    for name in PISTE_PAGES:
        path = UI / name
        assert path.is_file(), name
        assert any(_is_analyse(module) for module in _all_imports(path)), name
        loaded = [module for module in _loaded_imports(path) if _is_analyse(module)]
        assert not loaded, (name, loaded)


def test_new_library_modules_import_neither_ui_backtest_nor_analyse() -> None:
    for name in (
        "controls.py",
        "data_files.py",
        "runs.py",
        "reports.py",
        "model/export.py",
        "model/views.py",
        "outing_views.py",
    ):
        for module in _source_imports(SOURCE / name):
            if name == "runs.py" and module in RUNS_BACKTEST_MODULES:
                continue
            assert not module.startswith(
                (
                    "mountain_perf.ui",
                    "mountain_perf.backtest",
                    "mountain_perf.analyse",
                )
            ), (name, module)


def test_streamlit_configuration_is_local_and_without_telemetry() -> None:
    with (ROOT / ".streamlit" / "config.toml").open("rb") as stream:
        configuration = tomllib.load(stream)
    assert configuration == {
        "server": {"address": "localhost", "headless": True},
        "browser": {"gatherUsageStats": False},
    }


def test_just_ui_runs_with_the_analyse_extra() -> None:
    """La recette ``ui`` lance l'appli avec les extras ``tableau`` et ``analyse`` : les
    pages de la piste lisent ``processed/`` (pyarrow) (AN2-3, annexe A.6)."""
    lines = [
        line
        for line in (ROOT / "justfile").read_text(encoding="utf-8").splitlines()
        if "streamlit run src/mountain_perf/ui/app.py" in line
    ]
    assert len(lines) == 1, lines
    assert "--extra tableau" in lines[0]
    assert "--extra analyse" in lines[0]
