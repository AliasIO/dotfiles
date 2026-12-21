"""Find actual catalog deltas. A branch behind its parent contributes nothing."""

import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

from . import catalog
from . import github as gh
from .history import normalize
from .storage import HOME, load, save


def common(repo, base, head):
    gh.repository(repo)
    if not gh.SHA.fullmatch(base) or not gh.SHA.fullmatch(head):
        raise ValueError("Invalid comparison")
    if head == base:
        return head
    cache = HOME / "comparisons" / f"{base}-{head}.json"
    if cache.exists():
        return load(cache)
    try:
        data = json.loads(gh.read(f"repos/{repo}/compare/{base}...{head}?per_page=1"))
        ancestor = data["merge_base_commit"]["sha"]
    except gh.NoCommonAncestor:
        # Branches imported as separate histories use the reviewed catalog baseline.
        ancestor = None
    save(cache, ancestor)
    return ancestor


def difference(before, after, reviewed):
    changes = {}
    for field in sorted(before.keys() | after.keys()):
        old, new = set(before.get(field, [])), set(after.get(field, []))
        added = new - old - set(reviewed.get(field, []))
        removed = old - new
        if added:
            changes[field] = sorted(added)
        # Preserve explicit narrowing or removal of overly broad rules.
        if removed and not (new - old):
            changes["-" + field] = sorted(removed)
    return changes


def inspect(ref, paths, baseline):
    repo, head, base = ref["repo"], ref["sha"], ref["base"]
    if base:
        base = common(repo, base, head)
        if base == head:
            return [], []
    new = catalog.tree(repo, head, paths)
    old = catalog.tree(repo, base, paths) if base else {}
    rows, invalid = [], []
    for path, sha in new.items():
        if old.get(path) == sha:
            continue
        try:
            before = catalog.blob(repo, old[path]) if path in old else {}
            after = catalog.blob(repo, sha)
        except json.JSONDecodeError as error:
            # An immutable malformed blob cannot improve by retrying the same bytes.
            invalid.append({"path": path, "line": error.lineno, "reason": error.msg})
            continue
        for name, current in after.items():
            delta = difference(
                before.get(name, {}).get("fields", {}),
                current["fields"],
                baseline.get(normalize(name), {}),
            )
            if delta:
                rows.append(
                    {
                        "name": name,
                        "host": current["host"],
                        "file": path,
                        "signals": delta,
                    }
                )
    return rows, invalid


def link(ref, item):
    url = f"https://github.com/{ref['repo']}/blob/{ref['sha']}/{quote(item['file'])}"
    if ref["name"].startswith("pull/"):
        return f"https://github.com/{ref['repo']}/{ref['name']}", url
    return url, url


def scan(sources, refs, previous):
    primary = {r["repo"].lower(): r["sha"] for r in refs if r["name"] == "default"}
    results, pending, stats, errors = {}, {}, Counter(), {}
    for ref in refs:
        key = ref["id"] + "/" + ref["name"]
        stats[ref["name"].split("/")[0]] += 1
        prior = previous.get(key, {})
        source = sources[ref["id"]]
        if prior.get("sha") == ref["sha"] and prior.get("paths") == source["paths"]:
            results[key] = {**prior, "repo": ref["repo"]}
            continue
        if not ref["base"]:
            parent = (source["parent"] or "").lower()
            base = catalog.REVIEWED.get(ref["repo"].lower()) or primary.get(parent)
            if not base and parent in ("eugent/wappalyzer", "tomnomnom/wappalyzer"):
                base = catalog.ORIGINAL
            ref = {**ref, "base": base}
        identity = (ref["base"], ref["sha"], tuple(source["paths"]))
        pending.setdefault(identity, []).append((key, ref))
    stats["inspected"] = sum(map(len, pending.values()))
    stats["comparisons"] = len(pending)
    if pending:
        baseline = catalog.baseline()

        def worker(identity):
            _, ref = pending[identity][0]
            try:
                return (*inspect(ref, identity[2], baseline), None)
            except (ValueError, RuntimeError) as error:
                # Isolate a broken public proposal without advancing that reference.
                return [], [], str(error)[:120]

        with ThreadPoolExecutor(max_workers=3) as pool:
            for identity, (delta, invalid, error) in zip(
                pending, pool.map(worker, pending), strict=True
            ):
                for key, ref in pending[identity]:
                    if error:
                        errors[key] = {
                            "repo": ref["repo"],
                            "sha": ref["sha"],
                            "error": error,
                        }
                    else:
                        results[key] = {
                            **ref,
                            "paths": list(identity[2]),
                            "changes": delta,
                            "invalid": invalid,
                        }
    return results, dict(stats), errors
