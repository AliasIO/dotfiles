"""Keep a single lead per product across sources. Prior decisions outrank fresh copies."""

import csv
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

from . import catalog, changes, history
from .history import digest, normalize
from .storage import EXTENSION

FILES = (
    "new.csv",
    "existing.csv",
    "decisions.csv",
    "verified.csv",
    "evidence720/review.csv",
)
SHARED = {
    "github.com",
    "gitlab.com",
    "wordpress.org",
    "npmjs.com",
    "apps.shopify.com",
    "marketplace.magento.com",
    "sourceforge.net",
    "bitbucket.org",
}


def import_research(folder):
    names, hosts, counts, seen = {}, {}, {}, {}
    for filename in FILES:
        with (Path(folder) / filename).open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        if not rows:
            raise ValueError("Empty research file " + filename)
        counts[filename] = len(rows)
        for row in rows:
            name = row.get("Product") or row.get("Technology") or row["Candidate"]
            key = normalize(name)
            verdict = row.get("Decision") or row.get("Status") or row["Queue"]
            detail = (
                row.get("Disposition")
                or row.get("Reason")
                or row.get("Review note", "")
            )
            names[key] = {"name": name, "decision": verdict, "note": detail[:240]}
            alias = normalize(row.get("Catalog name", ""))
            if alias:
                names[alias] = names[key]
            host = catalog.domain(row.get("Website", ""))
            if host and host not in SHARED:
                hosts.setdefault(host, []).append(key)
            # A product can occur in another review under a predecessor or sibling name.
            for url in re.findall(
                r"https?://[^ |,]+", row.get("Sources or checked pages", "")
            ):
                host = catalog.domain(url)
                if host and host not in SHARED:
                    seen.setdefault(host, set()).add(key)
    cited = {host: sorted(keys) for host, keys in seen.items()}
    return {"names": names, "hosts": hosts, "counts": counts, "cited": cited}


def historical_names(rev):
    # Top-level deleted keys include products retired, renamed or consolidated since publication.
    log = subprocess.check_output(
        [
            "git",
            "-C",
            EXTENSION,
            "log",
            "--no-merges",
            "--format=",
            "-U0",
            "-G",
            '^  ".*": \\{',
            rev,
            "--",
            "src/technologies/*.json",
        ]
    ).decode("utf-8", errors="replace")
    return sorted(
        {
            normalize(json.loads(s))
            for s in re.findall(r'^-  (".*"): \{$', log, re.MULTILINE)
        }
    )


def fresh(signals, existing):
    result = {}
    for field, values in signals.items():
        current = set(existing.get(field.lstrip("-"), []))
        delta = (
            set(values) & current if field.startswith("-") else set(values) - current
        )
        if delta:
            result[field] = sorted(delta)
    return result


class Candidates(NamedTuple):
    products: dict
    sites: dict
    counts: Counter

    def topics(self):
        return {
            key: sorted(lead["hosts"] - SHARED) for key, lead in self.products.items()
        }


def candidates(refs, canonical):
    current = {normalize(name): name for name in canonical}
    sites = defaultdict(set)
    for name, item in canonical.items():
        sites[item["host"]].add(name)
    grouped, stats = {}, Counter()
    for key in sorted(refs):
        ref = refs[key]
        for item in ref["changes"]:
            stats["source_rows"] += 1
            name, host = item["name"], item["host"]
            product = normalize(name)
            official = current.get(product)
            signals = fresh(
                item["signals"], canonical.get(official, {}).get("fields", {})
            )
            if not signals:
                stats["covered"] += 1
                continue
            lead = grouped.setdefault(
                product,
                {
                    "name": official or name,
                    "track": "FIX" if official else "ADD",
                    "hosts": set(),
                    "sources": {},
                    "changes": set(),
                },
            )
            if host:
                lead["hosts"].add(host)
            url, file = changes.link(ref, item)
            lead["sources"][file] = {"url": url, "fields": sorted(signals)}
            lead["changes"].update(
                (field, value) for field, values in signals.items() for value in values
            )
    for lead in grouped.values():
        for host in lead["hosts"]:
            sites[host].add(lead["name"])
    return Candidates(grouped, sites, stats)


def queue(candidates, research, archive, deleted, ledger):
    stats = candidates.counts.copy()
    index = history.index(archive)
    result = {}
    for key, item in candidates.products.items():
        lead = {**item, "hosts": sorted(item["hosts"])}
        hits = index.get(digest(key), [])
        matches = set()
        for host in lead["hosts"]:
            if host not in SHARED:
                matches.update(candidates.sites.get(host, set()))
                for known in (research["hosts"], research.get("cited", {})):
                    for domain in (
                        host,
                        "help." + host,
                        "docs." + host,
                        "support." + host,
                    ):
                        matches.update(
                            research["names"][alias]["name"]
                            for alias in known.get(domain, [])
                        )
        matches.discard(lead["name"])
        prior = research["names"].get(key)
        checks = {}
        if hits:
            checks["tickets"] = sorted(hits)
        if prior:
            checks["research"] = prior
        if key in deleted and lead["track"] == "ADD":
            checks["deleted"] = True
        if matches:
            checks["sameHost"] = sorted(matches)
        lead["checks"] = checks
        lead["signals"] = sorted(
            digest(field + ":" + value) for field, value in lead.pop("changes")
        )
        lead["fingerprint"] = digest(json.dumps(lead["signals"]))
        result[key] = lead
    apply_ledger(result, ledger)
    stats.update(lead["status"] for lead in result.values())
    return result, dict(stats)


def issue_key(key, lead):
    # One ADD per product. A later FIX can be distinct after a material signal change.
    return key if lead["track"] == "ADD" else key + "/" + lead["fingerprint"]


def apply_ledger(leads, ledger):
    records = defaultdict(list)
    for identifier, row in ledger.items():
        records[identifier.split("/", 1)[0]].append((identifier, row))
    for key, lead in leads.items():
        previous = records.get(key, [])
        checks = lead["checks"]
        signals = set(lead.get("signals", []))
        lead["status"] = "related" if checks or previous else "review"
        for identifier, decision in previous:
            state = decision["state"]
            if state == "pending":
                lead["status"] = "pending"
                break
            same = decision.get("fingerprint") == lead["fingerprint"] or (
                signals and signals.issubset(decision.get("signals", []))
            )
            if state == "filed":
                if identifier == issue_key(key, lead) or same:
                    lead["status"] = "filed"
                    continue
                number = int(decision["url"].rsplit("/", 1)[1])
                checks["tickets"] = sorted({number, *checks.get("tickets", [])})
            elif same and lead["status"] != "filed":
                lead["status"] = "held"
            elif decision.get("reason"):
                checks["previousHold"] = decision["reason"]
