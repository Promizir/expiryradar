"""AST static-analysis test enforcing strict academic DSA purity inside dsa/.

Verifies that every Python file inside dsa/ is 100% pure, from-scratch Python:
- Zero forbidden libraries (streamlit, bisect, heapq, networkx, collections,
  pandas, altair, plotly, numpy).
- Zero built-in sorting or hash-table shortcuts (.sort(), sorted(), dict(), set()).
- Zero dict/set literals or comprehensions ({...}).
"""

from __future__ import annotations

import ast
from pathlib import Path

DSA_DIR = Path(__file__).resolve().parent.parent / "dsa"

FORBIDDEN_IMPORTS: frozenset[str] = frozenset(
    {
        "streamlit",
        "bisect",
        "heapq",
        "networkx",
        "collections",
        "pandas",
        "altair",
        "plotly",
        "numpy",
    }
)

FORBIDDEN_BUILTIN_CALLS: frozenset[str] = frozenset({"sorted", "dict", "set"})
FORBIDDEN_ATTR_CALLS: frozenset[str] = frozenset({"sort"})


def _collect_dsa_python_files() -> list[Path]:
    return sorted(DSA_DIR.rglob("*.py"))


def test_dsa_directory_has_source_files() -> None:
    files = _collect_dsa_python_files()
    assert len(files) >= 2, f"Expected DSA source files in {DSA_DIR}, found {files}"


def test_dsa_academic_purity_ast() -> None:
    """Parse every file in dsa/ and assert zero forbidden imports, calls, or literals."""
    violations: list[str] = []

    for py_file in _collect_dsa_python_files():
        rel_path = py_file.relative_to(DSA_DIR.parent)
        source = py_file.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(rel_path))

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root_mod = alias.name.split(".")[0]
                    if root_mod in FORBIDDEN_IMPORTS:
                        violations.append(
                            f"{rel_path}:{node.lineno} forbidden import '{alias.name}'"
                        )

            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    root_mod = node.module.split(".")[0]
                    if root_mod in FORBIDDEN_IMPORTS:
                        violations.append(
                            f"{rel_path}:{node.lineno} forbidden from-import '{node.module}'"
                        )

            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_BUILTIN_CALLS:
                    violations.append(
                        f"{rel_path}:{node.lineno} forbidden builtin call '{node.func.id}()'"
                    )
                elif (
                    isinstance(node.func, ast.Attribute)
                    and node.func.attr in FORBIDDEN_ATTR_CALLS
                ):
                    violations.append(
                        f"{rel_path}:{node.lineno} forbidden method call '.{node.func.attr}()'"
                    )

            elif isinstance(node, (ast.Dict, ast.DictComp)):
                violations.append(
                    f"{rel_path}:{node.lineno} forbidden dict literal/comprehension"
                )

            elif isinstance(node, (ast.Set, ast.SetComp)):
                violations.append(
                    f"{rel_path}:{node.lineno} forbidden set literal/comprehension"
                )

    assert not violations, "Academic purity violations found in dsa/:\n" + "\n".join(violations)
