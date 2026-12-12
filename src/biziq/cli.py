from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from importlib.metadata import version

from .client import BizIQClient, BizIQError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="biziq", description="Query the BizIQ public API.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {version('biziq-sdk')}")
    commands = parser.add_subparsers(dest="command", required=True)

    lookup = commands.add_parser("lookup", help="find a company by INN or OGRN")
    lookup.add_argument("query", help="company INN or OGRN")
    lookup.add_argument("--count", type=int, default=1)
    lookup.set_defaults(handler=BizIQClient.find_by_id)

    search = commands.add_parser("search", help="search companies by name or partial identifier")
    search.add_argument("query")
    search.add_argument("--count", type=int, default=5)
    search.set_defaults(handler=BizIQClient.suggest)

    risk = commands.add_parser("risk", help="look up counterparty risk and reliability grade")
    risk.add_argument("query", help="company INN, OGRN or OGRNIP")
    risk.set_defaults(handler=BizIQClient.risk)

    finances = commands.add_parser("finances", help="read annual financial indicators")
    finances.add_argument("query", help="INN or OGRN")
    finances.set_defaults(handler=BizIQClient.finances)

    enforcements = commands.add_parser("enforcements", help="look up enforcement proceedings")
    enforcements.add_argument("query", help="INN or company OGRN")
    enforcements.add_argument("--state", choices=("all", "active", "completed"), default="all")
    enforcements.add_argument("--limit", type=int, default=50)
    enforcements.set_defaults(handler=BizIQClient.enforcements)

    history = commands.add_parser("history", help="read registry history")
    history.add_argument("query", help="INN, OGRN or OGRNIP")
    history.add_argument("--count", type=int, default=100)
    history.add_argument("--from", dest="from_date", metavar="YYYY-MM-DD")
    history.add_argument("--to", dest="to_date", metavar="YYYY-MM-DD")
    history.set_defaults(handler=BizIQClient.history)

    software = commands.add_parser("software", help="find a company's registry software")
    software.add_argument("query", help="INN, OGRN or OGRNIP")
    software.set_defaults(handler=BizIQClient.software)

    limits = commands.add_parser("limits", help="show current rate limits")
    limits.set_defaults(handler=BizIQClient.limits)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = vars(build_parser().parse_args(argv))
    arguments.pop("command")
    handler = arguments.pop("handler")

    try:
        with BizIQClient() as client:
            result = handler(client, **arguments)
    except BizIQError as error:
        print(f"biziq: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def mcp_main() -> int:
    try:
        from .mcp_bridge import run
    except ModuleNotFoundError as error:
        if error.name != "mcp":
            raise
        print("biziq-mcp requires the biziq-sdk[mcp] extra", file=sys.stderr)
        return 1

    run()
    return 0
