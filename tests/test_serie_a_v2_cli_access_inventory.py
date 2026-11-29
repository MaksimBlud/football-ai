"""Ensure every original V2 CLI with live data access is guarded before the boundary."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_LIVE_ENTRYPOINTS = {
    "serie_a_v2_forward_capture.py",
    "serie_a_v2_current_form_forward_capture.py",
    "serie_a_v2_current_form_source_capture.py",
    "serie_a_v2_frozen_shadow_preview.py",
    "serie_a_v2_live_diagnostic_report.py",
}
EXTERNAL_MODULES = {"database", "supabase"}
EXTERNAL_CALLS = {
    "capture_forward_with_source_preflight",
    "capture_source_archive",
    "create_client",
    "discover_archives",
    "fetch_public_history",
    "fetch_saved_upcoming_serie_a_quotes",
    "get_archive",
    "verify_latest_source_archive",
}


def _call_name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _dynamic_import_names(tree):
    names = {"__import__", "import_module"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "importlib":
            for alias in node.names:
                if alias.name == "import_module":
                    names.add(alias.asname or alias.name)
    return names


def _is_external_import(node, dynamic_names):
    if isinstance(node, ast.Import):
        return any(alias.name.split(".", 1)[0] in EXTERNAL_MODULES for alias in node.names)
    if isinstance(node, ast.ImportFrom):
        return (node.module or "").split(".", 1)[0] in EXTERNAL_MODULES
    if isinstance(node, ast.Call) and _call_name(node.func) in dynamic_names and node.args:
        target = node.args[0]
        return (
            isinstance(target, ast.Constant)
            and isinstance(target.value, str)
            and target.value.split(".", 1)[0] in EXTERNAL_MODULES
        )
    return False


def _live_imports(tree):
    dynamic_names = _dynamic_import_names(tree)
    return [
        node for node in ast.walk(tree)
        if _is_external_import(node, dynamic_names)
    ]


def _live_calls(tree):
    return [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call) and _call_name(node.func) in EXTERNAL_CALLS
    ]


def test_original_v2_live_cli_inventory_is_complete_and_guarded_before_external_access():
    discovered = {}
    for path in sorted(ROOT.glob("serie_a_v2_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=path.name)
        if _live_imports(tree):
            discovered[path.name] = tree

    assert set(discovered) == EXPECTED_LIVE_ENTRYPOINTS

    for filename, tree in discovered.items():
        top_level_live_imports = [
            node for node in tree.body
            if isinstance(node, (ast.Import, ast.ImportFrom))
            and _is_external_import(node, _dynamic_import_names(tree))
        ]
        assert not top_level_live_imports, filename

        main = next(
            node for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name == "main"
        )
        guards = [
            node for node in ast.walk(main)
            if isinstance(node, ast.Call)
            and _call_name(node.func) == "require_private_repository"
        ]
        assert guards, filename
        guard_line = min(node.lineno for node in guards)

        boundaries = _live_imports(main) + _live_calls(main)
        assert boundaries, filename
        assert all(node.lineno > guard_line for node in boundaries), filename



def test_live_import_inventory_detects_direct_aliased_and_dynamic_import_forms():
    tree = ast.parse(
        """
import database as db
import supabase.auth as auth
from supabase import create_client
import importlib
importlib.import_module("database")
from importlib import import_module as load
load("supabase")
__import__("database")
"""
    )
    assert len(_live_imports(tree)) == 6
