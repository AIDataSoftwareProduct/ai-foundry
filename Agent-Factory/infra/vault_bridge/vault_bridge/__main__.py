"""CLI. Every command can print JSON, so harnesses parse typed output instead of tables.

    python -m vault_bridge status
    python -m vault_bridge search "query" [--limit 8] [--index graph|kb ...] [--json]
    python -m vault_bridge packet LIB-DEC-20261125-001 [--hops 2] [--json]
    python -m vault_bridge submit < envelope.json
    python -m vault_bridge apply [--dry-run] [--refresh]
    python -m vault_bridge contract
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import (BridgeError, Manifest, Outbox, SearchQuery, VaultReader, apply_pending,
               describe_contract, envelope_from_dict, to_dict)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m vault_bridge")
    ap.add_argument("--root", type=Path, help="Knowledge-Factory root (default: $KF_ROOT or auto-detect)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=8)
    s.add_argument("--index", action="append", choices=["graph", "kb"])
    s.add_argument("--json", action="store_true")
    p = sub.add_parser("packet")
    p.add_argument("node")
    p.add_argument("--limit", type=int, default=12)
    p.add_argument("--hops", type=int, default=2)
    p.add_argument("--json", action="store_true")
    sub.add_parser("submit")
    a = sub.add_parser("apply")
    a.add_argument("--dry-run", action="store_true")
    a.add_argument("--refresh", action="store_true", help="refresh the graph index after applying")
    sub.add_parser("contract")
    args = ap.parse_args(argv)

    try:
        manifest = Manifest.load(args.root)
        if args.cmd == "status":
            print(json.dumps(to_dict(VaultReader(manifest).status()), indent=2))
        elif args.cmd == "search":
            q = SearchQuery(args.query, limit=args.limit, indexes=tuple(args.index or ("graph", "kb")))
            res = VaultReader(manifest).search(q)
            if args.json:
                print(json.dumps(to_dict(res), indent=2, ensure_ascii=False))
            else:
                print(f"{res.mode.value} · {len(res.hits)} hits · {res.elapsed_ms} ms"
                      + (f" · abstained: {', '.join(res.abstained)}" if res.abstained else ""))
                for n in res.notes:
                    print("note:", n)
                for i, h in enumerate(res.hits, 1):
                    print(f"{i:>2}. [{h.provenance.index}] {h.title} · {h.id}"
                          + (f" § {h.provenance.anchor}" if h.provenance.anchor else ""))
        elif args.cmd == "packet":
            pkt = VaultReader(manifest).packet(args.node, args.limit, args.hops)
            if args.json:
                print(json.dumps(to_dict(pkt), indent=2, ensure_ascii=False))
            else:
                print(f"seed: {pkt.seed.id} ({pkt.seed.kind})")
                for n in pkt.neighbors:
                    print(f"  hop {n.hop} {n.relation:<15} {n.hit.id}")
        elif args.cmd == "submit":
            env = envelope_from_dict(json.load(sys.stdin))
            print(Outbox(manifest).submit(env))
        elif args.cmd == "apply":
            print(json.dumps(to_dict(apply_pending(manifest, dry_run=args.dry_run, refresh=args.refresh)), indent=2))
        elif args.cmd == "contract":
            print(json.dumps(describe_contract(), indent=2))
    except (BridgeError, FileNotFoundError, json.JSONDecodeError) as error:
        print(f"vault_bridge: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
