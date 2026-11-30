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


def _contains_external_boundary(node, dynamic_names):
    for child in ast.walk(node):
        if _is_external_import(child, dynamic_names):
            return True
        if isinstance(child, ast.Call) and _call_name(child.func) in EXTERNAL_CALLS:
            return True
    return False


def _guard_is_unconditional_and_precedes_boundaries(main, tree):
    direct_guards = [
        index for index, statement in enumerate(main.body)
        if isinstance(statement, ast.Expr)
        and isinstance(statement.value, ast.Call)
        and _call_name(statement.value.func) == "require_private_repository"
    ]
    if len(direct_guards) != 1:
        return False

    guard_index = direct_guards[0]
    all_guard_calls = [
        node for node in ast.walk(main)
        if isinstance(node, ast.Call)
        and _call_name(node.func) == "require_private_repository"
    ]
    if len(all_guard_calls) != 1:
        return False

    dynamic_names = _dynamic_import_names(tree)
    return all(
        not _contains_external_boundary(statement, dynamic_names)
        for statement in main.body[:guard_index + 1]
    )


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
        assert _guard_is_unconditional_and_precedes_boundaries(main, tree), filename

        boundaries = _live_imports(main) + _live_calls(main)
        assert boundaries, filename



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



def test_private_guard_contract_rejects_conditional_nested_late_and_duplicate_guards():
    samples = {
        "unconditional": """def main():
    require_private_repository(token="")
    from database import supabase
""",
        "conditional": """def main():
    if live:
        require_private_repository(token="")
    from database import supabase
""",
        "nested": """def main():
    def guard():
        require_private_repository(token="")
    from database import supabase
""",
        "late": """def main():
    from database import supabase
    require_private_repository(token="")
""",
        "try_block": """def main():
    try:
        require_private_repository(token="")
    except Exception:
        pass
    from database import supabase
""",
        "duplicate": """def main():
    require_private_repository(token="")
    if live:
        require_private_repository(token="")
    from database import supabase
""",
    }
    for name, source in samples.items():
        tree = ast.parse(source, filename=f"{name}.py")
        main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
        assert _guard_is_unconditional_and_precedes_boundaries(main, tree) is (name == "unconditional"), name
