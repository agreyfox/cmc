#!/usr/bin/env python3
"""Minimal data miner using DuckDB when available (non-interactive)."""
import sys


def main():
    if len(sys.argv) < 3:
        print("❌ ErrorCode: Usage: data_miner.py <db_path> <sql>", file=sys.stderr)
        sys.exit(2)

    db_path = sys.argv[1]
    sql = " ".join(sys.argv[2:])

    try:
        import duckdb  # type: ignore
    except Exception as exc:
        print(f"❌ ErrorCode: DuckDBNotAvailable: {exc}", file=sys.stderr)
        sys.exit(3)

    try:
        con = duckdb.connect(db_path)
        result = con.execute(sql).fetchall()
        for row in result:
            print(row)
    except Exception as exc:
        print(f"❌ ErrorCode: QueryFailed: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
