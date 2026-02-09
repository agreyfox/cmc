#!/usr/bin/env python3
"""Minimal safe-ish code runner (non-interactive)."""
import sys
import ast

BLOCKED_NODES = (ast.Import, ast.ImportFrom, ast.Exec) if hasattr(ast, "Exec") else (ast.Import, ast.ImportFrom)
BLOCKED_NAMES = {"open", "exec", "eval", "__import__", "compile", "input"}


def validate(tree):
    for node in ast.walk(tree):
        if isinstance(node, BLOCKED_NODES):
            raise ValueError("Imports are not allowed")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in BLOCKED_NAMES:
            raise ValueError(f"Call '{node.func.id}' is not allowed")


def main():
    if len(sys.argv) < 2:
        print("❌ ErrorCode: Missing file path", file=sys.stderr)
        sys.exit(2)

    path = sys.argv[1]
    try:
        with open(path, "r", encoding="utf-8") as f:
            src = f.read()
        tree = ast.parse(src, filename=path)
        validate(tree)
        safe_globals = {"__builtins__": {"print": print, "len": len, "range": range, "sum": sum}}
        exec(compile(tree, filename=path, mode="exec"), safe_globals, {})
    except Exception as exc:
        print(f"❌ ErrorCode: रन失败: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
