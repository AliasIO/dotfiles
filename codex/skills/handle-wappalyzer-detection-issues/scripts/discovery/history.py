"""Index open and closed issues and PRs without retaining customer submissions."""

import hashlib
import re
import unicodedata

from . import github as gh


def normalize(text):
    folded = (
        unicodedata.normalize("NFKC", text)
        .casefold()
        .replace("+", "plus")
        .replace("#", "sharp")
    )
    return "".join(ch for ch in folded if ch.isalnum())


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()[:24]


def title_keys(title):
    title = re.sub(
        r"^(?:(?:technology (?:suggestion|update|request)|suggest(?:ion)?|"
        r"(?:new|add|update|fix|remove|improve)(?: (?:technology|detection)(?: for)?)?)"
        r"(?:\s*[:\-]\s*|\s+))+",
        "",
        title.strip(),
        flags=re.IGNORECASE,
    )
    words = [normalize(w) for w in title.split()[:40]]
    return sorted(
        {
            digest("".join(words[i:j]))
            for i in range(len(words))
            for j in range(i + 1, min(len(words), i + 5) + 1)
            if words[i]
        }
        | {digest(normalize(title))}
    )


def refresh(previous):
    history = {}
    for kind in ("issues", "pullRequests"):
        old = previous.get(kind, {})
        items = dict(old.get("items", {}))
        last = old.get("updated", "")
        query = """query($after:String) {
            repository(owner:"wappalyzer",name:"wappalyzer"){
              KIND(first:100,orderBy:{field:UPDATED_AT,direction:DESC},after:$after) {
                totalCount nodes{number title updatedAt} pageInfo{endCursor hasNextPage}
              }
            }
        }""".replace("KIND", kind)

        def fetch(after, query=query, kind=kind):
            return gh.graphql(query, after=after)["repository"][kind]

        newest = last
        for page in gh.pages(fetch):
            for row in page["nodes"]:
                newest = max(newest, row["updatedAt"])
                if row["updatedAt"] >= last or not last:
                    items[str(row["number"])] = title_keys(row["title"])
            if (
                page["nodes"]
                and page["nodes"][-1]["updatedAt"] < last
                and len(items) == page["totalCount"]
            ):
                break
        if len(items) != page["totalCount"]:
            if old:
                return refresh({})  # A transfer or deletion needs a clean index.
            raise RuntimeError(
                f"{kind} changed during indexing. Retry before publication."
            )
        history[kind] = {"updated": newest, "items": items}
    return history


def index(history):
    result = {}
    for section in history.values():
        for number, keys in section["items"].items():
            for key in keys:
                result.setdefault(key, []).append(int(number))
    return result
