"""CLI: `giss create-admin`, `giss seed`. Пока заглушки (T0b)."""

import argparse
import sys
from collections.abc import Sequence

NOT_IMPLEMENTED_EXIT_CODE = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="giss", description="Giss: служебные команды")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("create-admin", help="создать первого администратора (заглушка)")
    sub.add_parser("seed", help="загрузить начальные справочники (заглушка)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    print(f"giss {args.command}: команда ещё не реализована", file=sys.stderr)
    return NOT_IMPLEMENTED_EXIT_CODE


def cli() -> None:
    raise SystemExit(main())


if __name__ == "__main__":
    cli()
