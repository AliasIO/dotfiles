#!/usr/bin/env python3
"""Scan public catalogs or review one lead. Only publish --apply creates an issue."""

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from discovery import catalog, changes, heads, history, inventory, publication, screen
from discovery.storage import HOME, load, locked, save


def scan(args):
    if args.research:
        save(HOME / "research.json", screen.import_research(args.research))
    research = load(HOME / "research.json")
    previous = load(HOME / "state.json", {})
    registry = load(HOME / "inventory.json", {})
    weekly = args.weekly or inventory.weekly_due(
        registry.get("week"), inventory.today()
    )
    if weekly:
        registry = inventory.discover(registry)
        save(HOME / "inventory.json", registry)
    sources = registry["sources"]
    skipped = []
    try:
        refs = list(heads.revisions(sources, skipped))
    except heads.UnavailableSource:
        if weekly:
            raise
        registry = inventory.discover(registry)
        weekly = True
        save(HOME / "inventory.json", registry)
        sources = registry["sources"]
        skipped.clear()
        refs = list(heads.revisions(sources, skipped))
    if not refs:
        raise RuntimeError("No catalog references found")
    records, comparisons, errors = changes.scan(sources, refs, previous.get("refs", {}))
    comparisons["excludedPRs"] = skipped
    return finish(registry, research, records, comparisons, errors, weekly)


def finish(registry, research, records, comparisons, errors, weekly):
    sha, current = catalog.published()
    retired = load(HOME / "retired.json", {})
    if retired.get("sha") != sha:
        retired = {"sha": sha, "names": screen.historical_names(sha)}
        save(HOME / "retired.json", retired)
    candidates = screen.candidates(records, current)
    archive = history.refresh(
        load(HOME / "history.json", {}), candidates.topics(), registry["week"]
    )
    save(HOME / "history.json", archive)
    ledger = load(HOME / "ledger.json", {})
    leads, counts = screen.queue(
        candidates, research, archive, set(retired["names"]), ledger
    )
    summary = {
        "day": inventory.today().isoformat(),
        "master": sha,
        "definitions": len(current),
        "research": research["counts"],
        "archive": {k: len(v["items"]) for k, v in archive.items()},
        "comments": sum(sum(v["comments"].values()) for v in archive.values()),
        "week": registry["week"],
        "refreshed": weekly,
        "networks": registry["networks"],
        "repositories": registry["repositories"],
        "sources": len(registry["sources"]),
        "missing": registry["missing"],
        "refs": comparisons,
        "failed": len(errors),
        "invalid": sum(len(ref.get("invalid", [])) for ref in records.values()),
        "leads": len(leads),
        "counts": counts,
        "pending": [k for k, v in ledger.items() if v["state"] == "pending"],
    }
    # Advance only the refs whose reads succeeded, with their complete review queue.
    save(
        HOME / "state.json",
        {"summary": summary, "refs": records, "errors": errors, "queue": leads},
    )
    return summary


def operate(args):
    if args.action == "scan":
        return scan(args)
    state = load(HOME / "state.json")
    ledger = load(HOME / "ledger.json", {})
    if args.action == "reconcile":
        return publication.reconcile(
            history.normalize(args.product), ledger, args.number
        )
    if args.action == "summary":
        return state["summary"]
    if args.action == "errors":
        return {
            "retry": state["errors"],
            "invalid": [
                {"repo": r["repo"], "sha": r["sha"], **error}
                for r in state["refs"].values()
                for error in r.get("invalid", [])
            ],
        }
    queue = state["queue"]
    screen.apply_ledger(queue, ledger)
    if args.action == "list":
        rows = sorted(
            (key, v["name"], v["track"], len(v["sources"]))
            for key, v in queue.items()
            if v["status"] == args.status
            and (not args.track or v["track"] == args.track)
        )
        return {
            "count": len(rows),
            "leads": rows[args.offset : args.offset + args.limit],
        }
    if args.action == "publish":
        review = load(args.file)
        key = history.normalize(review["name"])
        if state["summary"]["day"] != inventory.today().isoformat():
            raise RuntimeError("Run today's scan first")
        return publication.publish(
            key, queue[key], review, ledger, state["summary"]["master"], args.apply
        )
    key = history.normalize(args.product)
    lead = queue[key]
    if args.action == "show":
        if args.check:
            lead["live_matches"] = publication.preflight(key, lead, args.alias)
        return lead
    if args.action == "hold":
        if lead["status"] in ("pending", "filed") or not args.reason.strip():
            raise ValueError("Use a reason and an unfiled lead")
        identifier = screen.issue_key(key, lead)
        ledger[identifier] = {
            "state": "held",
            "day": inventory.today().isoformat(),
            "fingerprint": lead["fingerprint"],
            "signals": lead["signals"],
            "reason": args.reason,
        }
        save(HOME / "ledger.json", ledger)
        return ledger[identifier]


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    scan_cmd = commands.add_parser(
        "scan", help="Daily scan with automatic Monday refresh"
    )
    scan_cmd.add_argument(
        "--weekly",
        action="store_true",
        help="Force discovery and update the source inventory",
    )
    scan_cmd.add_argument(
        "--research", type=Path, help="Import reconciled research before scanning"
    )
    commands.add_parser("summary")
    commands.add_parser("errors")
    listing = commands.add_parser("list")
    listing.add_argument(
        "--status",
        choices=["review", "related", "held", "filed", "pending"],
        default="review",
    )
    listing.add_argument("--track", choices=["ADD", "FIX"])
    listing.add_argument("--offset", type=int, default=0)
    listing.add_argument("--limit", type=int, default=25)
    show = commands.add_parser("show")
    show.add_argument("product")
    show.add_argument("--check", action="store_true")
    show.add_argument("--alias", action="append", default=[])
    hold = commands.add_parser("hold")
    hold.add_argument("product")
    hold.add_argument("reason")
    reconcile = commands.add_parser(
        "reconcile", help="Verify a recorded attempt against an existing issue"
    )
    reconcile.add_argument("product")
    reconcile.add_argument("number", type=int)
    publish = commands.add_parser("publish")
    publish.add_argument("file", type=Path)
    publish.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    with locked():
        result = operate(args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if args.action == "scan" and (result["failed"] or result["pending"]):
            sys.exit(2)


if __name__ == "__main__":
    cli()
