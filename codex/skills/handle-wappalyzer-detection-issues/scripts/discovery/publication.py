"""A reviewer supplies independent evidence. Only the installation bot can file."""

import json
import re
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from . import catalog
from . import github as gh
from .history import digest, normalize
from .inventory import MELBOURNE, today
from .screen import SHARED, issue_key
from .storage import EXTENSION, HOME, save

BOT = Path(__file__).resolve().parents[1] / "bot.mjs"
LIMIT = 5
MARKER = "wappalyzer-catalog-v1-"
AUTHOR = "wappalyzer-contributions"
ISSUE_URL = f"https://github.com/{gh.REPO}/issues/"


def search(term):
    if not term.strip() or re.search(r'["\\\r\n]', term):
        raise ValueError("Invalid search term")
    query = """query($term:String!,$after:String){
        search(type:ISSUE,query:$term,first:100,after:$after){
          issueCount pageInfo{endCursor hasNextPage}
          nodes{...on Issue{number} ...on PullRequest{number}}
        }}"""
    query_text = f'repo:{gh.REPO} "{term}" in:title,body,comments'
    matches = set()
    for page in gh.pages(
        lambda after: gh.graphql(query, term=query_text, after=after)["search"]
    ):
        if page["issueCount"] > 100:
            raise RuntimeError("Too many related reports to confirm novelty")
        matches.update(row["number"] for row in page["nodes"])
    if len(matches) != page["issueCount"]:
        raise RuntimeError("Incomplete duplicate search")
    return matches


def recent():
    query = """query($after:String){
        repository(owner:"wappalyzer",name:"wappalyzer"){
          issues(first:50,after:$after,orderBy:{field:CREATED_AT,direction:DESC}){
             pageInfo{endCursor hasNextPage} nodes{number author{login} createdAt body}
          }
        }}"""
    found = {}
    for page in gh.pages(
        lambda after: gh.graphql(query, after=after)["repository"]["issues"]
    ):
        for issue in page["nodes"]:
            if (
                datetime.fromisoformat(issue["createdAt"]).astimezone(MELBOURNE).date()
                < today()
            ):
                return found
            author = (issue["author"] or {}).get("login", "")
            match = re.search(
                r"<!-- " + MARKER + r"([a-f0-9]{24}) -->", issue["body"] or ""
            )
            if match and author in (AUTHOR, AUTHOR + "[bot]"):
                found[issue["number"]] = match[1]
    return found


def preflight(key, lead, aliases):
    if lead["status"] in {"filed", "pending", "held"}:
        raise ValueError(f"Already {lead['status']}")
    if search(MARKER + digest(issue_key(key, lead))):
        raise ValueError("Catalog issue already exists")
    terms = {lead["name"], *lead["hosts"], *aliases} - SHARED
    hits = set(lead["checks"].get("tickets", []))
    for term in sorted(terms):
        hits.update(search(term))
    return sorted(hits)


def validate_url(url):
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or not catalog.domain(url)
        or parsed.username
        or parsed.password
        or re.search(r'[\s<>()"\\]', url)
        or parsed.port
    ):
        raise ValueError("Use a plain public HTTPS URL")
    return url


def draft(key, lead, review, hits):
    if (
        review["name"] != lead["name"]
        or normalize(lead["name"]) != key
        or review["fingerprint"] != lead["fingerprint"]
    ):
        raise ValueError("Stale review")
    if review["source"] not in lead["sources"]:
        raise ValueError("Use the exact pinned source URL from this lead")
    related = review.get("unrelated", {})
    if set(related) != {str(n) for n in hits} or not all(
        s.strip() for s in related.values()
    ):
        raise ValueError(
            f"Review full reports and account for every incidental match: {hits}"
        )
    if (lead["checks"] or lead["track"] == "FIX") and not review.get(
        "new_evidence", ""
    ).strip():
        raise ValueError("Related work requires a documented, materially new finding")
    examples = [validate_url(u) for u in review["examples"]]
    if len({catalog.domain(u) for u in examples}) < 2:
        raise ValueError("Verify two independent integrations")
    control = validate_url(review["control"])
    if catalog.domain(control) in {catalog.domain(u) for u in examples}:
        raise ValueError("Choose an unrelated control")
    docs = validate_url(review["documentation"])
    if (
        docs in examples
        or docs == control
        or any(
            docs.startswith("/".join(url.split("/")[:5]) + "/")
            for url in lead["sources"]
        )
    ):
        raise ValueError("Provide independent publisher evidence")
    for text in (
        lead["name"],
        review["opportunity"],
        review["observed"],
        review["exclude"],
    ):
        if not text.strip() or re.search(
            r"[@<>\r\n]|— Codex|Submitted by|Customer note", text, re.IGNORECASE
        ):
            raise ValueError("Use concise, original, single-line text without mentions")
    verb = "Add" if lead["track"] == "ADD" else "Improve"
    title = f"{verb} detection for {lead['name']}"
    links = ", ".join(f"[{catalog.domain(u)}]({u})" for u in examples)
    ref = lead["sources"][review["source"]]["url"]
    source = f"[Catalog lead]({review['source']})"
    if ref != review["source"]:
        source += f" ([upstream proposal]({ref}))"
    body = (
        f"{review['opportunity']}\n\n"
        f"{review['observed']}\n\n"
        f"Verified on {links}.\n\n"
        f"{review['exclude']} Control checked on [{catalog.domain(control)}]({control}).\n\n"
        f"[Publisher reference]({docs}) · {source}\n\n"
        f"<!-- {MARKER}{digest(issue_key(key, lead))} -->"
    )
    return title, body


def bot(*args):
    return subprocess.run(
        ["node", str(BOT), *args],
        cwd=EXTENSION,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
    ).stdout.strip()


def publish(key, lead, review, ledger, sha, apply):
    hits = preflight(key, lead, review.get("aliases", []))
    title, body = draft(key, lead, review, hits)
    if not apply:
        return {"title": title, "body": body, "matches": hits}
    bot("check")
    if catalog.published()[0] != sha:
        raise RuntimeError(
            "Master changed. Refresh catalog and recheck the opportunity."
        )
    remote = recent()
    identifier = issue_key(key, lead)
    if (
        digest(identifier) in remote.values()
        or ledger.get(identifier, {}).get("state") == "filed"
        or any(row["state"] == "pending" for row in ledger.values())
    ):
        raise RuntimeError("A prior submission exists. Reconcile it before retrying.")
    day = today().isoformat()
    recorded = [
        k
        for k, row in ledger.items()
        if row.get("day") == day and row["state"] in ("pending", "filed")
    ]
    if len(remote) + sum(digest(k) not in remote.values() for k in recorded) >= LIMIT:
        raise RuntimeError("Melbourne daily limit reached")
    receipt = {
        "state": "pending",
        "fingerprint": lead["fingerprint"],
        "day": day,
        "review": review,
        "signals": lead.get("signals", []),
        "master": sha,
        "title": title,
        "signed": digest(body + "\n\n— Codex"),
    }
    with tempfile.TemporaryDirectory() as temp:
        file = Path(temp) / "issue.md"
        file.write_text(body, encoding="utf-8")
        # Record the attempt before the sole POST. A timeout may still have created the issue.
        ledger[identifier] = receipt
        save(HOME / "ledger.json", ledger)
        url = bot("issue", title, str(file))
        if not re.fullmatch(re.escape(ISSUE_URL) + r"[1-9]\d*", url):
            raise RuntimeError("Unexpected issue response, reconcile before continuing")
    receipt.update(state="filed", url=url)
    save(HOME / "ledger.json", ledger)
    return {"url": url}


def reconcile(key, ledger, number):
    """Only confirm an existing issue. Never guess whether a timed-out POST failed."""
    entries = [
        (k, v)
        for k, v in ledger.items()
        if k.split("/", 1)[0] == key
        and (v["state"] == "pending" or v.get("url") == ISSUE_URL + str(number))
    ]
    if number < 1 or len(entries) != 1:
        raise ValueError("Expected one matching submission")
    identifier, receipt = entries[0]
    issue = json.loads(gh.read(f"repos/{gh.REPO}/issues/{number}"))
    url = ISSUE_URL + str(number)
    if (
        issue.get("pull_request")
        or issue["html_url"] != url
        or issue["user"]["login"] != AUTHOR + "[bot]"
        or issue["title"] != receipt["title"]
        or digest(issue["body"]) != receipt["signed"]
        or MARKER + digest(identifier) not in issue["body"]
    ):
        raise ValueError("Remote issue does not match the recorded submission")
    receipt.update(state="filed", url=url)
    save(HOME / "ledger.json", ledger)
    return {"url": url, "status": issue["state"]}
