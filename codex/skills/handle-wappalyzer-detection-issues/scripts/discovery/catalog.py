"""Compare browser-facing signals only. External patterns are never executed."""

import base64
import hashlib
import io
import json
import re
import subprocess
import tarfile
from functools import lru_cache, wraps
from threading import Lock
from urllib.parse import urlparse

from . import github as gh
from .history import digest, normalize
from .inventory import LAYOUTS
from .storage import EXTENSION, HOME, load, save

# Public snapshots included in the December reconciliation, plus the last open tree.
ORIGINAL = "471c2fb0b093973c098bd1855b89c8cde4997479"
REVIEWED = {
    "enthec/webappanalyzer": "b9c6f52d6dbfa9990cf733c54dc3a003e8c2b611",
    "httparchive/wappalyzer": "a30c547f49244f532d8b8ff7fd7d9c1ad14014dd",
}
FIELDS = {
    "cookies",
    "css",
    "dns",
    "dom",
    "headers",
    "html",
    "js",
    "meta",
    "probe",
    "robots",
    "scriptSrc",
    "scripts",
    "text",
    "url",
    "xhr",
    "implies",
    "requires",
    "requiresCategory",
    "excludes",
    "certIssuer",
    "comments",
    "commentPairs",
    "scriptResponses",
    "versionResolution",
}
MAX_BLOB = 12 * 1024 * 1024
LOCKS = tuple(Lock() for _ in range(32))


def shared_object(func):
    # Mirrors often change together. Fetch a shared Git object only once per run.
    @wraps(func)
    def read(repo, sha, *args):
        with LOCKS[hash(sha) % len(LOCKS)]:
            return func(repo, sha, *args)

    return read


def domain(url):
    try:
        parsed = urlparse(url if "://" in url else "https://" + url)
        host = (parsed.hostname or "").lower().removeprefix("www.")
        if re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", host):
            return host
    except ValueError:
        pass
    return ""


def signals(value, path=()):
    if isinstance(value, list):
        for item in value:
            yield from signals(item, path)
    elif isinstance(value, dict) and value:
        for key, item in value.items():
            yield from signals(item, (*path, key))
    else:
        yield digest(json.dumps([*path, value], sort_keys=True))


def products(data):
    if not isinstance(data, dict):
        return {}
    for key in ("technologies", "apps"):
        if isinstance(data.get(key), dict) and "cats" not in data[key]:
            data = data[key]
            break
    result = {}
    for name, item in data.items():
        if (
            not isinstance(item, dict)
            or not ("cats" in item or FIELDS.intersection(item))
            or len(name) > 140
        ):
            continue
        if not normalize(name) or not name.isprintable():
            continue
        site = item.get("website", "")
        fields = {
            f: sorted(set(signals(item[f])))
            for f in sorted(FIELDS.intersection(item))
            if item[f]
        }
        result[name] = {
            "host": domain(site) if isinstance(site, str) else "",
            "fields": fields,
        }
    return result


def local(rev):
    archive = subprocess.check_output(
        ["git", "-C", EXTENSION, "archive", rev, "src/technologies"]
    )
    result = {}
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for member in tar:
            if member.isfile() and member.name.endswith(".json"):
                result.update(products(json.load(tar.extractfile(member))))
    if len(result) < 1000:
        raise RuntimeError("Unexpected local catalog")
    return result


def published():
    repo = gh.graphql(
        'query{repository(owner:"wappalyzer",name:"wappalyzer"){'
        "databaseId defaultBranchRef{name target{oid}}}}"
    )["repository"]
    branch = repo["defaultBranchRef"]
    if repo["databaseId"] != gh.REPO_ID or branch["name"] != "master":
        raise RuntimeError("Verify catalog identity and default branch")
    sha = branch["target"]["oid"]
    if not gh.SHA.fullmatch(sha):
        raise RuntimeError("Invalid catalog revision")
    if subprocess.call(
        ["git", "-C", EXTENSION, "cat-file", "-e", sha], stderr=subprocess.DEVNULL
    ):
        subprocess.run(
            [
                "git",
                "-C",
                EXTENSION,
                "fetch",
                "--no-recurse-submodules",
                "origin",
                "master",
            ],
            check=True,
        )
    return sha, local(sha)


@shared_object
def tree(repo, sha, paths):
    if not gh.SHA.fullmatch(sha) or not set(paths).issubset(LAYOUTS):
        raise ValueError("Unexpected source reference")
    cache = HOME / "trees" / (sha + ".json")
    if cache.exists():
        result = load(cache)
    else:
        fields = " ".join(
            f'p{i}:object(expression:"{sha}:{path}"){{oid ...on Tree{{entries{{name type oid}}}}}}'
            for i, path in enumerate(LAYOUTS)
        )
        response = gh.graphql("query{" + gh.repository(repo) + "{" + fields + "}}")[
            "repository"
        ]
        result = {}
        for i, path in enumerate(LAYOUTS):
            obj = response.get(f"p{i}")
            if not obj:
                continue
            if path.endswith(".json") and "entries" not in obj:
                result[path] = obj["oid"]
            for entry in obj.get("entries") or []:
                if entry["type"] == "blob" and re.fullmatch(
                    r"[\w .-]{1,100}\.json", entry["name"]
                ):
                    result[path + "/" + entry["name"]] = entry["oid"]
        save(cache, result)
    return {
        n: v for n, v in result.items() if n.rsplit("/", 1)[0] in paths or n in paths
    }


@lru_cache(maxsize=100)
@shared_object
def blob(repo, sha):
    gh.repository(repo)
    if not gh.SHA.fullmatch(sha):
        raise ValueError("Invalid blob")
    cache = HOME / "signals-v1" / (sha + ".json")
    if cache.exists():
        return load(cache)
    obj = json.loads(gh.read(f"repos/{repo}/git/blobs/{sha}"))
    if obj["encoding"] != "base64" or obj["size"] > MAX_BLOB:
        raise ValueError("Unsupported catalog size or encoding")
    raw = base64.b64decode(obj["content"])
    if hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest() != sha:
        raise RuntimeError("Catalog content mismatch")
    data = products(json.loads(raw))
    save(cache, data)
    return data


def baseline():
    result = {}

    def add(items):
        for name, record in items.items():
            by_field = result.setdefault(normalize(name), {})
            for field, values in record["fields"].items():
                by_field.setdefault(field, set()).update(values)

    add(local(ORIGINAL))
    for repo, rev in REVIEWED.items():
        files = tree(repo, rev, ["src/technologies"])
        if len(files) < 26:
            raise RuntimeError("Incomplete prior snapshot")
        for oid in files.values():
            add(blob(repo, oid))
    return result
