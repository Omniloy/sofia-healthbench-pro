"""``python -m scoring <subcommand>`` dispatcher."""

from __future__ import annotations

import sys

from . import verify as _verify_mod


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: python -m scoring verify <result_json>", file=sys.stderr)
        return 2
    sub, rest = argv[1], argv[2:]
    if sub == "verify":
        return _verify_mod.main(rest)
    print(f"unknown subcommand: {sub!r} (expected: verify)", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
