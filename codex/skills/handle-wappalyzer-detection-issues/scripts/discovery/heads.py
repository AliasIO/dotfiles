"""Identify immutable source revisions. Branches without PRs matter too."""

import json

from . import github as gh
from .inventory import SPLIT, safe

REFS = 'refs(refPrefix:"refs/heads/",first:100){nodes{name target{oid ...on Commit{committedDate}}}'
PRS = "pullRequests(states:OPEN,first:100){nodes{number headRefOid baseRefOid headRepository{databaseId isPrivate}}"
END = " pageInfo{hasNextPage endCursor}}"


def connection(repo, data, field):
    page = data[field.split("(")[0]]
    while True:
        yield from page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return
        query = (
            "query($after:String){"
            + gh.repository(repo)
            + "{"
            + field.replace("first:100", "first:100,after:$after")
            + END
            + "}}"
        )
        page = gh.graphql(query, after=page["pageInfo"]["endCursor"])["repository"][
            field.split("(")[0]
        ]


class UnavailableSource(RuntimeError):
    """Retry inventory once if a repository disappeared between weekly passes."""


def revisions(sources, skipped=None):
    ids = list(sources)
    for offset in range(0, len(ids), 8):
        chunk = ids[offset : offset + 8]
        query = (
            """query{nodes(ids:IDS){...on Repository{
            id nameWithOwner databaseId isPrivate isDisabled defaultBranchRef{name target{oid}}
            REFS PRS
        }}}""".replace("IDS", json.dumps(chunk))
            .replace("REFS", REFS + END)
            .replace("PRS", PRS + END)
        )
        for key, data in zip(
            chunk, gh.graphql(query, allow_missing=True)["nodes"], strict=True
        ):
            if not safe(data) or data["id"] != key:
                raise UnavailableSource(
                    "Unavailable source, refresh inventory: " + sources[key]["repo"]
                )
            repo = data["nameWithOwner"]
            default = data["defaultBranchRef"]
            if not default:
                continue
            for ref in connection(repo, data, REFS):
                if ref["target"].get("committedDate", "") < SPLIT:
                    continue
                primary = ref["name"] == default["name"]
                yield {
                    "id": key,
                    "repo": repo,
                    "name": "default" if primary else "branch/" + ref["name"],
                    "sha": ref["target"]["oid"],
                    "base": None if primary else default["target"]["oid"],
                }
            for pr in connection(repo, data, PRS):
                head_repo = pr.get("headRepository")
                if (
                    not head_repo
                    or head_repo["isPrivate"]
                    or head_repo["databaseId"] == gh.REPO_ID
                ):
                    if skipped is not None:
                        skipped.append(
                            {
                                "repo": repo,
                                "pull": pr["number"],
                                "reason": "unavailable"
                                if not head_repo
                                else "private or canonical",
                            }
                        )
                    continue
                yield {
                    "id": key,
                    "repo": repo,
                    "name": "pull/" + str(pr["number"]),
                    "sha": pr["headRefOid"],
                    "base": pr["baseRefOid"],
                }
