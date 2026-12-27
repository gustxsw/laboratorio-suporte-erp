"""Laboratório local de conciliação de pagamentos simulados."""
from __future__ import annotations
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

FIXTURE = Path(__file__).with_name("fixture.sql")
SQL = Path(__file__).with_name("diagnostico.sql")

def initialize(path: Path) -> None:
    # Exclusive creation protects existing databases.
    with path.open("xb"):
        pass
    try:
        with closing(sqlite3.connect(path)) as conn:
            conn.executescript(FIXTURE.read_text(encoding="utf-8"))
            conn.commit()
    except (OSError, sqlite3.Error):
        path.unlink()
        raise

def diagnose(path: Path) -> list[dict]:
    # Open mode=ro prevents changing the database or implicitly creating it.
    uri = path.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA query_only = ON")
        return [dict(row) for row in conn.execute(SQL.read_text(encoding="utf-8"))]

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("demo.sqlite"))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="Cria base exclusivamente fictícia; não sobrescreve")
    audit = sub.add_parser("diagnose", help="Consulta somente leitura")
    audit.add_argument("--json", action="store_true", help="Saída estruturada")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            initialize(args.db)
            print(f"Base fictícia criada: {args.db}")
        else:
            rows = diagnose(args.db)
            if args.json:
                print(json.dumps(rows, ensure_ascii=False, indent=2))
            else:
                print(f"Achados: {len(rows)}")
                for row in rows:
                    print(f"{row['severidade']:5} | {row['pedido']} | {row['codigo']} | {row['evidencia']}")
        return 0
    except (OSError, sqlite3.Error) as exc:
        parser.exit(1, f"Erro: {exc}\n")

if __name__ == "__main__":
    raise SystemExit(main())
