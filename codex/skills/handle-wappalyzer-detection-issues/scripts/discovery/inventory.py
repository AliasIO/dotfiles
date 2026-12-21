"""Find public catalog trees, including renamed forks and detached copies."""

import json
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from . import github as gh

MELBOURNE = ZoneInfo("Australia/Melbourne")
SPLIT = "2023-08-23"
ROOTS = (
    "HTTPArchive/wappalyzer",
    "enthec/webappanalyzer",
    "s0md3v/wappalyzer-next",
    "EugenT/Wappalyzer",
    "Lissy93/wapalyzer",
    "dochne/wappalyzer",
    "censys/wappalyzer",
    "RedMapleTech/wappalyzer-rm",
    "mihneamanolache/wappalyzer",
    "tylerpuig/wapalyzer-core",
    "dipnl/wappalyzer",
)
SEARCH = (
    "wappalyzer in:name",
    "wapalyzer in:name",
    "webappanalyzer in:name",
    '"wappalyzer" "fork" in:description',
    '"wappalyzer" "src/technologies" in:readme',
    '"AliasIO/wappalyzer" in:readme size:>5000',
    '"ElbertF/wappalyzer" in:readme',
    '"wappalyzer/wappalyzer" "fork" in:readme size:>20000',
    '"wappalyzer" "technology definitions" in:readme',
    '"wappalyzer" "technologies.json" in:readme',
    '"webappanalyzer" "fork" in:readme',
    '"wappalyzer" "src/drivers" in:readme',
    '"wappalyzer" "fingerprints" in:description',
)
LAYOUTS = (
    "src/technologies",
    "technologies",
    "technologies.json",
    "src/technologies.json",
    "wappalyzer/data/technologies.json",
)
INFO = """id databaseId nameWithOwner isPrivate isDisabled isArchived pushedAt
          forkCount parent {nameWithOwner isPrivate}"""
PATHS = " ".join(
    f'p{i}:object(expression:"HEAD:{path}"){{oid}}' for i, path in enumerate(LAYOUTS)
)


def today():
    return datetime.now(MELBOURNE).date()


def weekly_due(last, day):
    return not last or last < day.strftime("%G-W%V")


def safe(repo):
    return (
        repo
        and not repo["isPrivate"]
        and not repo["isDisabled"]
        and repo["databaseId"] != gh.REPO_ID
        and gh.SLUG.fullmatch(repo["nameWithOwner"])
    )


def search(term, start=None, end=None):
    query = """query($term:String!,$after:String){
       search(type:REPOSITORY,query:$term,first:100,after:$after){
          repositoryCount pageInfo{endCursor hasNextPage}
          nodes{...on Repository{INFO}}
       }}""".replace("INFO", INFO)
    start = start or date.fromisoformat(SPLIT)
    end = end or today()
    scope = f"{term} fork:true is:public pushed:{start}..{end}"
    for page in gh.pages(
        lambda after: gh.graphql(query, term=scope, after=after)["search"]
    ):
        if page["repositoryCount"] > 1000:
            if start >= end:
                raise RuntimeError(f"Too many matching repositories in one day: {term}")
            middle = start + timedelta(days=(end - start).days // 2)
            yield from search(term, start, middle)
            yield from search(term, middle + timedelta(days=1), end)
            return
        yield from page["nodes"]


def forks(repo):
    query = """query($after:String){REPO{forks(first:100,after:$after){
        pageInfo{endCursor hasNextPage} nodes{INFO}
    }}}""".replace("INFO", INFO).replace("REPO", gh.repository(repo))
    for page in gh.pages(
        lambda after: gh.graphql(query, after=after)["repository"]["forks"]
    ):
        yield from page["nodes"]


def discover(previous):
    # Keep node identities across renames. Never trust a recycled slug as the same project.
    known, active, walked, examined = {}, {}, set(), set()

    def include(repo):
        if safe(repo):
            known[repo["id"]] = repo

    for _, repo in gh.batch(ROOTS, INFO):
        include(repo)
    seeds = set(known)
    ids = list(previous.get("sources", {}))
    for offset in range(0, len(ids), 50):
        chunk = json.dumps(ids[offset : offset + 50])
        query = "query{nodes(ids:" + chunk + "){...on Repository{" + INFO + "}}}"
        for repo in gh.graphql(query, allow_missing=True)["nodes"]:
            include(repo)
    for term in SEARCH:
        for repo in search(term):
            include(repo)
    while True:
        examine = [
            r
            for r in known.values()
            if r["id"] not in examined
            and ((r["pushedAt"] or "")[:10] >= SPLIT or r["id"] in seeds)
        ]
        examined.update(r["id"] for r in examine)
        for _, repo in gh.batch(
            [r["nameWithOwner"] for r in examine], INFO + " " + PATHS, 16
        ):
            if not safe(repo):
                continue
            paths = [p for i, p in enumerate(LAYOUTS) if repo[f"p{i}"]]
            if paths:
                parent = repo["parent"]
                active[repo["id"]] = {
                    "repo": repo["nameWithOwner"],
                    "paths": paths,
                    "parent": parent["nameWithOwner"]
                    if parent and not parent["isPrivate"]
                    else None,
                    "archived": repo["isArchived"],
                }
        # Walk nested networks even through inactive intermediates.
        pending = [
            r
            for r in known.values()
            if r["id"] not in walked
            and r["forkCount"]
            and (r["id"] in active or r["id"] in seeds or r.get("network"))
        ]
        if not pending:
            break
        for repo in pending:
            walked.add(repo["id"])
            for fork in forks(repo["nameWithOwner"]):
                if safe(fork):
                    include(dict(fork, network=True))
    return {
        "week": today().strftime("%G-W%V"),
        "sources": active,
        "repositories": len(known),
        "examined": len(examined),
        "networks": len(walked),
        "missing": [
            x["repo"]
            for key, x in previous.get("sources", {}).items()
            if key not in active
        ],
    }
