"""Read-only GitHub access. Writes to the issue repository belong to bot.mjs."""

import json
import re
import subprocess
import time

REPO = "wappalyzer/wappalyzer"
REPO_ID = 514380
SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+")
SHA = re.compile(r"[a-f0-9]{40}")


class NoCommonAncestor(RuntimeError):
    """GitHub confirmed two readable refs have separate histories."""


def read(*args, allow_missing=False):
    for attempt in range(3):
        try:
            proc = subprocess.run(
                ["gh", "api", "--hostname", "github.com", *args],
                text=True,
                capture_output=True,
                timeout=90,
                check=False,
            )
        except subprocess.TimeoutExpired:
            if attempt == 2:
                raise RuntimeError("GitHub read timed out") from None
        else:
            if proc.returncode == 0:
                return proc.stdout
            if allow_missing and proc.stdout.startswith("{"):
                payload = json.loads(proc.stdout)
                if (
                    payload.get("data")
                    and payload.get("errors")
                    and all(e.get("type") == "NOT_FOUND" for e in payload["errors"])
                ):
                    return proc.stdout
            # Do not leak private responses, tokens, or customer text.
            status = re.search(r"HTTP (\d+)", proc.stderr)
            if (
                status
                and status[1] == "404"
                and proc.stderr.startswith("gh: No common ancestor between ")
            ):
                raise NoCommonAncestor("Unrelated histories")
            if (status and int(status[1]) < 500) or attempt == 2:
                raise RuntimeError(
                    "GitHub read failed " + (status[0] if status else "via gh")
                )
        time.sleep(2**attempt)


def graphql(query, *, allow_missing=False, **variables):
    if not query.lstrip().startswith("query"):
        raise ValueError("Expected a read-only GitHub query")
    args = ["graphql", "-f", "query=" + query]
    for key, value in variables.items():
        if value is not None:
            args.extend(("-f", key + "=" + value))
    result = json.loads(read(*args, allow_missing=allow_missing))
    if result.get("errors") and not (
        allow_missing
        and result.get("data")
        and all(e.get("type") == "NOT_FOUND" for e in result["errors"])
    ):
        raise RuntimeError("Incomplete GraphQL result")
    return result["data"]


def pages(fetch):
    after = None
    while True:
        page = fetch(after)
        yield page
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
        if not cursor or cursor == after:
            raise RuntimeError("GitHub pagination stalled")
        after = cursor


def repository(name):
    if not SLUG.fullmatch(name) or name.split("/")[1] in {".", ".."}:
        raise ValueError("Invalid repository name")
    owner, repo = name.split("/")
    return f'repository(owner:"{owner}",name:"{repo}")'


def batch(repos, fields, size=12):
    for index in range(0, len(repos), size):
        group = repos[index : index + size]
        query = " ".join(
            f"q{i}:{repository(name)}{{{fields}}}" for i, name in enumerate(group)
        )
        result = graphql("query {" + query + "}", allow_missing=True)
        for i, name in enumerate(group):
            yield name, result[f"q{i}"]
